"""Batch ETL: ingest two feeds, normalize, quarantine, then publish a snapshot."""
import csv
import json
import re
import sqlite3
from contextlib import closing
import unicodedata
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
import pandas as pd
from src.config import ROOT, RAW, PROCESSED, KNOWLEDGE, DB, DISTRICTS
from src.generate_data import generate

FIELDS = ["listing_id","project_id","district","price_vnd","area_m2","bedrooms","listed_date","source"]
COMPARE = FIELDS[:-1]
ALIASES = {"thu duc":"Thủ Đức","tp thu duc":"Thủ Đức","binh thanh":"Bình Thạnh","quan 7":"Quận 7","q7":"Quận 7","tan binh":"Tân Bình"}

def normalize(text):
    s = unicodedata.normalize("NFD",str(text).strip().lower().replace("đ","d"))
    return " ".join("".join(c for c in s if not unicodedata.combining(c)).split())

def parse_price(value):
    v = normalize(value)
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*(ty|trieu|vnd)", v)
    if not m: raise ValueError("invalid_price")
    multiplier = {"ty":10**9,"trieu":10**6,"vnd":1}[m[2]]
    result = Decimal(m[1].replace(",","."))*multiplier
    if result != int(result) or not 100_000_000 <= result <= 100_000_000_000:
        raise ValueError("invalid_price")
    return int(result)

def parse_area(value):
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*(?:m²|m2)?",normalize(value))
    if not m: raise ValueError("invalid_area")
    v=float(m[1].replace(",","."))
    if not 10 <= v <= 1000: raise ValueError("invalid_area")
    return v

def parse_date(value):
    for fmt in ("%Y-%m-%d","%d/%m/%Y"):
        try:
            d=datetime.strptime(value.strip(),fmt).date()
            if d.year!=2026: raise ValueError("outside_snapshot_date")
            return d.isoformat()
        except ValueError: pass
    raise ValueError("invalid_date")

def normalize_row(row, projects):
    if not re.fullmatch(r"L\d{5}|LX\d{3}",row["listing_id"].strip()):
        raise ValueError("invalid_listing_id")
    pid=row["project_id"].strip()
    if pid not in projects: raise ValueError("unknown_project")
    district=ALIASES.get(normalize(row["district_raw"]))
    if district is None: raise ValueError("unknown_district")
    if district!=projects[pid]["district"]: raise ValueError("project_district_mismatch")
    price=parse_price(row["price_raw"])
    area=parse_area(row["area_raw"])
    if not re.fullmatch(r"[1-9]|10",row["bedrooms_raw"].strip()):
        raise ValueError("invalid_bedrooms")
    listed_date=parse_date(row["date_raw"])
    return dict(listing_id=row["listing_id"].strip(),project_id=pid,district=district,price_vnd=price,
                area_m2=area,bedrooms=int(row["bedrooms_raw"]),listed_date=listed_date,source=row["source"])

def clean(raw, projects):
    """Return canonical rows and one disposition per excluded raw row."""
    valid=[]; issues=[]
    for row in raw.to_dict("records"):
        try: valid.append((row,normalize_row(row,projects)))
        except (ValueError,InvalidOperation) as err:
            issues.append(dict(source=row["source"],row_number=row["row_number"],listing_id=row["listing_id"],status="invalid",reason=str(err)))
    groups={}
    for original,norm in valid: groups.setdefault(norm["listing_id"],[]).append((original,norm))
    accepted=[]
    for group in groups.values():
        signatures={tuple(n[k] for k in COMPARE) for _,n in group}
        if len(signatures)>1:
            for o,n in group: issues.append(dict(source=o["source"],row_number=o["row_number"],listing_id=n["listing_id"],status="conflict",reason="conflicting_canonical_listing"))
        else:
            accepted.append(group[0][1])
            for o,n in group[1:]: issues.append(dict(source=o["source"],row_number=o["row_number"],listing_id=n["listing_id"],status="duplicate",reason="identical_canonical_listing"))
    df=pd.DataFrame(accepted,columns=FIELDS).sort_values("listing_id").reset_index(drop=True)
    audit=pd.DataFrame(issues,columns=["source","row_number","listing_id","status","reason"]).sort_values(["source","row_number"]).reset_index(drop=True)
    assert len(raw)==len(df)+len(audit)
    assert df.listing_id.is_unique
    return df,audit

def load_raw():
    frames=[]
    for p in sorted(RAW.glob("feed_*.csv")):
        df=pd.read_csv(p,dtype=str,keep_default_na=False,encoding="utf-8-sig")
        df["source"]=p.stem
        df["row_number"]=range(2,len(df)+2)
        frames.append(df)
    if not frames: raise FileNotFoundError("Generate data first.")
    return pd.concat(frames,ignore_index=True)

def run(regenerate=True):
    if regenerate: generate()
    PROCESSED.mkdir(parents=True,exist_ok=True)
    projects={x["id"]:x for x in json.loads((KNOWLEDGE/"projects.json").read_text(encoding="utf-8"))}
    raw=load_raw()
    df,audit=clean(raw,projects)
    # Publish a fully validated temporary database, then atomically replace previous snapshot.
    temp=DB.with_suffix(".tmp")
    if temp.exists(): temp.unlink()
    with closing(sqlite3.connect(temp)) as conn, conn:
        conn.executescript((ROOT/"sql/schema.sql").read_text())
        conn.executemany("INSERT INTO projects VALUES (?,?,?)",[(p["id"],p["name"],p["district"]) for p in projects.values()])
        conn.executemany("INSERT INTO listings VALUES (?,?,?,?,?,?,?,?)",df.itertuples(index=False,name=None))
        assert conn.execute("PRAGMA integrity_check").fetchone()[0]=="ok"
        assert conn.execute("PRAGMA foreign_key_check").fetchall()==[]
    temp.replace(DB)
    df["price_per_m2_vnd"]=df.price_vnd/df.area_m2
    df.to_csv(PROCESSED/"listings_clean.csv",index=False,encoding="utf-8-sig")
    audit.to_csv(PROCESSED/"quality_issues.csv",index=False,encoding="utf-8-sig")
    stats=dict(raw_rows=int(len(raw)),clean_rows=int(len(df)),excluded_rows=int(len(audit)),
               dispositions={k:int(v) for k,v in audit.status.value_counts().items()},
               conflict_ids=int(audit.loc[audit.status=="conflict","listing_id"].nunique()),
               district_count=int(df.district.nunique()),project_count=int(df.project_id.nunique()),
               median_price_vnd=float(df.price_vnd.median()),median_ppm_vnd=float(df.price_per_m2_vnd.median()),
               raw_sources={k:int(v) for k,v in raw.source.value_counts().items()})
    (PROCESSED/"quality_summary.json").write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding="utf-8")
    district=df.groupby("district",as_index=False).agg(listing_count=("listing_id","count"),median_price_vnd=("price_vnd","median"),median_ppm_vnd=("price_per_m2_vnd","median"))
    district.to_csv(PROCESSED/"district_summary.csv",index=False,encoding="utf-8-sig")
    monthly=df.assign(month=df.listed_date.str[:7]).groupby("month",as_index=False).agg(listing_count=("listing_id","count"),median_price_vnd=("price_vnd","median"))
    monthly.to_csv(PROCESSED/"monthly_summary.csv",index=False,encoding="utf-8-sig")
    return stats

if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
