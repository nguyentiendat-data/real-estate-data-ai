from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
KNOWLEDGE = ROOT / "data" / "knowledge"
DB = PROCESSED / "real_estate.sqlite"
DISTRICTS = ["Thủ Đức", "Bình Thạnh", "Quận 7", "Tân Bình"]
