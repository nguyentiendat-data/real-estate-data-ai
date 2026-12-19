"""Deterministic fake feeds; no scraped data, real property names or customer PII."""
import csv
import json
import random
from datetime import date, timedelta
from src.config import RAW, KNOWLEDGE

PROJECTS = [
    dict(id="P01", name="Atlas Garden", district="Thủ Đức", amenities="Hồ bơi, phòng gym và vườn nội khu", parking="Một tầng hầm dành cho cư dân", handover="Quý 2/2027 (kịch bản mô phỏng)", pet="Cho phép thú cưng nhỏ khi có dây dắt", blocks="2 tòa"),
    dict(id="P02", name="Lotus Horizon", district="Thủ Đức", amenities="Sân chơi trẻ em, thư viện và đường chạy bộ", parking="Hai tầng hầm dành cho cư dân", handover="Quý 4/2027 (kịch bản mô phỏng)", pet="Không cho phép thú cưng tại khu sinh hoạt chung", blocks="3 tòa"),
    dict(id="P03", name="Cedar Walk", district="Bình Thạnh", amenities="Phòng đọc sách, khu BBQ và sân cầu lông", parking="Bãi đỗ xe nổi có mái che", handover="Quý 1/2028 (kịch bản mô phỏng)", pet="Cho phép chó mèo nhỏ đã đăng ký", blocks="1 tòa"),
    dict(id="P04", name="River Mosaic", district="Quận 7", amenities="Hồ bơi, sân tennis và phòng làm việc chung", parking="Hai tầng hầm và khu đỗ xe khách", handover="Quý 3/2027 (kịch bản mô phỏng)", pet="Cho phép thú cưng trong căn hộ theo nội quy", blocks="4 tòa"),
    dict(id="P05", name="Orchid Court", district="Quận 7", amenities="Vườn thiền, khu vui chơi và phòng gym", parking="Một tầng hầm và bãi xe nổi", handover="Quý 2/2028 (kịch bản mô phỏng)", pet="Không cho phép vật nuôi trong căn hộ demo", blocks="2 tòa"),
    dict(id="P06", name="Maple Square", district="Tân Bình", amenities="Sân thể thao, siêu thị mini và khu sinh hoạt chung", parking="Bãi xe tầng trệt", handover="Quý 1/2027 (kịch bản mô phỏng)", pet="Cho phép mèo đã đăng ký", blocks="3 tòa"),
]
FIELDS = ["listing_id","project_id","district_raw","price_raw","area_raw","bedrooms_raw","date_raw"]
ALIASES = {"Thủ Đức":"TP Thu Duc", "Bình Thạnh":"Binh Thanh", "Quận 7":"Q7", "Tân Bình":"Tan Binh"}
BASE_PPM = {"Thủ Đức": 46, "Bình Thạnh": 72, "Quận 7": 63, "Tân Bình": 53}

def encode(rec, alternate=False):
    price = rec["price_million"]
    return dict(listing_id=rec["listing_id"], project_id=rec["project_id"],district_raw=ALIASES[rec["district"]] if alternate else rec["district"],
        price_raw=f"{price/1000:.3f} tỷ" if alternate else f"{price} triệu",
        area_raw=f'{rec["area"]} m²' if alternate else str(rec["area"]),
        bedrooms_raw=str(rec["bedrooms"]),date_raw=rec["date"].strftime("%d/%m/%Y") if alternate else rec["date"].isoformat())

def generate(seed=42):
    RAW.mkdir(parents=True, exist_ok=True)
    KNOWLEDGE.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    records = []
    for i in range(1200):
        p = PROJECTS[i % len(PROJECTS)]
        day = date(2026,1,1) + timedelta(days=rng.randrange(334))
        beds = rng.choice([1,2,2,2,3,3,4])
        area = rng.randint(35+18*(beds-1),55+23*(beds-1))
        ppm = BASE_PPM[p["district"]] + rng.uniform(-9,9) + (day.month-1)*0.45
        price = max(500, round(area*ppm/10)*10)
        records.append(dict(listing_id=f"L{i+1:05d}", project_id=p["id"], district=p["district"], price_million=price, area=area, bedrooms=beds,date=day))
    feeds = [[],[]]
    for i,r in enumerate(records):
        feeds[i%2].append(encode(r,bool(i%2)))
    for i in range(30):
        feeds[(i+1)%2].append(encode(records[i],not bool(i%2)))
    for i in range(30,36):
        changed = dict(records[i],price_million=records[i]["price_million"]+350)
        feeds[(i+1)%2].append(encode(changed,not bool(i%2)))
    bad = [("price_raw",""),("price_raw","-1 triệu"),("price_raw","999 xu"),("area_raw","0"),("area_raw","rộng"),
           ("bedrooms_raw","0"),("bedrooms_raw","nhiều"),("date_raw","31/02/2026"),("district_raw","Unknown"),
           ("project_id","P99"),("district_raw","Quận 7"),("listing_id","")]
    for j,(field,value) in enumerate(bad):
        row = encode(dict(records[0],listing_id=f"LX{j:03d}"),bool(j%2))
        row[field] = value
        feeds[j%2].append(row)
    for j,rows in enumerate(feeds):
        with (RAW/f"feed_{'a' if j==0 else 'b'}.csv").open("w",newline="",encoding="utf-8-sig") as f:
            w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    (KNOWLEDGE/"projects.json").write_text(json.dumps(PROJECTS,ensure_ascii=False,indent=2),encoding="utf-8")
    return sum(map(len,feeds))

if __name__ == "__main__":
    print(f"Generated {generate()} synthetic raw rows.")
