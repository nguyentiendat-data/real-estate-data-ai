import json
import sqlite3
import unittest
from pathlib import Path
import pandas as pd
from src.config import DB,PROCESSED,KNOWLEDGE,ROOT
from src.pipeline import parse_price,parse_area,parse_date,normalize,run,load_raw,clean
class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stats=run()
        cls.cleaned=pd.read_csv(PROCESSED/"listings_clean.csv")
        cls.audit=pd.read_csv(PROCESSED/"quality_issues.csv")
    def test_parse_billions(self): self.assertEqual(parse_price("2,350 tỷ"),2_350_000_000)
    def test_parse_millions(self): self.assertEqual(parse_price("2350 triệu"),2_350_000_000)
    def test_parse_vnd(self): self.assertEqual(parse_price("2350000000 VND"),2_350_000_000)
    def test_bad_price(self):
        for p in ("","-1 tỷ","3 xu","0 triệu","200 tỷ"):
            with self.subTest(price=p), self.assertRaises(ValueError): parse_price(p)
    def test_area_format(self): self.assertEqual(parse_area("71,5 m²"),71.5)
    def test_bad_area(self):
        with self.assertRaises(ValueError): parse_area("0 m2")
    def test_date_format(self): self.assertEqual(parse_date("25/03/2026"),"2026-03-25")
    def test_bad_date(self):
        with self.assertRaises(ValueError): parse_date("31/02/2026")
    def test_normalize(self): self.assertEqual(normalize("  TP Thủ  Đức "),"tp thu duc")
    def test_conservation(self): self.assertEqual(self.stats["raw_rows"],len(self.cleaned)+len(self.audit))
    def test_counts(self): self.assertEqual((len(self.cleaned),len(self.audit)),(1194,54))
    def test_duplicate_disposition(self): self.assertEqual(int((self.audit.status=="duplicate").sum()),30)
    def test_invalid_disposition(self): self.assertEqual(int((self.audit.status=="invalid").sum()),12)
    def test_conflict_quarantines_all(self):
        conflict=self.audit[self.audit.status=="conflict"]
        self.assertEqual(len(conflict),12)
        self.assertEqual(conflict.listing_id.nunique(),6)
        self.assertTrue(set(conflict.listing_id).isdisjoint(self.cleaned.listing_id))
    def test_no_duplicate_ids(self): self.assertTrue(self.cleaned.listing_id.is_unique)
    def test_ppm_math(self):
        expected=self.cleaned.price_vnd/self.cleaned.area_m2
        self.assertTrue(((expected-self.cleaned.price_per_m2_vnd).abs()<0.00001).all())
    def test_idempotent_snapshot(self):
        raw=load_raw()
        projects={p["id"]:p for p in json.loads((KNOWLEDGE/"projects.json").read_text())}
        a,b=clean(raw,projects);c,d=clean(raw,projects)
        pd.testing.assert_frame_equal(a,c);pd.testing.assert_frame_equal(b,d)
    def test_sql_join_count(self):
        with sqlite3.connect(DB) as c:
            self.assertEqual(c.execute("SELECT COUNT(*) FROM listing_metrics").fetchone()[0],1194)
            self.assertEqual(c.execute("PRAGMA foreign_key_check").fetchall(),[])
    def test_sql_median_matches_pandas(self):
        query=(ROOT/"sql/analytics.sql").read_text().split(";")[0]
        with sqlite3.connect(DB) as c:
            rows=c.execute(query).fetchall()
        for district,count,med in rows:
            f=self.cleaned[self.cleaned.district==district]
            self.assertEqual(count,len(f));self.assertAlmostEqual(med,f.price_per_m2_vnd.median(),places=5)
if __name__=="__main__": unittest.main()
