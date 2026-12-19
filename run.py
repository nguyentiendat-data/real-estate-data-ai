"""One command to regenerate the synthetic snapshot, evaluation and dashboard."""
import json
from src.pipeline import run
from src.config import ROOT
from src.evaluate import evaluate
from src.build_dashboard import build
from src.build_preview import build as build_preview

if __name__=="__main__":
    stats=run()
    results,_=evaluate()
    path=build()
    build_preview()
    print(json.dumps({"quality":stats,"evaluation":results,"dashboard":str(path.relative_to(ROOT))},ensure_ascii=False,indent=2))
