import json
import sqlite3
from contextlib import closing
from src.config import ROOT,DB,PROCESSED,DISTRICTS

def build():
    with closing(sqlite3.connect(DB)) as conn:
        conn.row_factory=sqlite3.Row
        rows=[dict(r) for r in conn.execute("SELECT * FROM listing_metrics ORDER BY listing_id")]
    quality=json.loads((PROCESSED/"quality_summary.json").read_text(encoding="utf-8"))
    evaluation=json.loads((ROOT/"evaluation/results.json").read_text(encoding="utf-8"))["metrics"]
    snapshot=json.dumps(dict(rows=rows,quality=quality,evaluation=evaluation,districts=DISTRICTS),ensure_ascii=False).replace("<","\\u003c")
    template=(ROOT/"dashboard/template.html").read_text(encoding="utf-8")
    path=ROOT/"dashboard/index.html"
    path.write_text(template.replace("__SNAPSHOT__",snapshot),encoding="utf-8")
    return path
if __name__=="__main__":
    print(build())
