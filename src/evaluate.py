"""Fixed curated benchmark. Measures local prototype, not arbitrary LLM accuracy."""
import csv
import json
from collections import Counter
from src.config import ROOT
from src.assistant import Retriever,ask

def evaluate():
    cases=json.loads((ROOT/"evaluation/cases.json").read_text(encoding="utf-8"))
    r=Retriever()
    details=[]
    for c in cases:
        result=ask(c["question"],r)
        expected=c.get("expected")
        correct=False; baseline_hit=None; improved_hit=None; baseline_top1=None
        if c["kind"]=="retrieval":
            baseline=[chunk.source_id for _,chunk in r.ranked(c["question"])[:3]]
            baseline_hit=c["source"] in baseline
            baseline_top1=baseline[0]==c["source"]
            improved_hit=c["source"] in result["retrieval_ids"]
            correct=result["mode"]=="retrieval" and bool(result["citations"]) and result["citations"][0]["source_id"]==c["source"] and expected in result["answer"] and result["citations"][0]["excerpt"]==result["value"]
        elif c["kind"]=="analytics":
            correct=result["mode"]=="analytics" and result.get("metric")==c["metric"] and result["value"]==expected and bool(result["citations"]) and result["citations"][0]["source_id"]=="SQL:listing_metrics"
        else:
            correct=result["mode"]=="abstention" and not result["citations"] and result["value"] is None
        details.append(dict(id=c["id"],kind=c["kind"],question=c["question"],expected=expected,expected_source=c.get("source"),
                            actual_mode=result["mode"],actual_value=result["value"],actual_answer=result["answer"],actual_sources=[x["source_id"] for x in result["citations"]],
                            passed=correct,baseline_hit_at_3=baseline_hit,baseline_top1=baseline_top1,scoped_hit_at_3=improved_hit))
    grouped={}
    for k in ("retrieval","analytics","abstention"):
        group=[d for d in details if d["kind"]==k]
        grouped[k]={"passed":sum(x["passed"] for x in group),"total":len(group)}
    facts=[d for d in details if d["kind"]=="retrieval"]
    metrics=dict(total=len(details),passed=sum(d["passed"] for d in details),by_kind=grouped,
                 retrieval_recall_at_3_baseline=sum(d["baseline_hit_at_3"] for d in facts)/len(facts),
                 retrieval_top1_baseline=sum(d["baseline_top1"] for d in facts)/len(facts),
                 retrieval_recall_at_3_scoped=sum(d["scoped_hit_at_3"] for d in facts)/len(facts),
                 evaluated_mode="local extractive retrieval + SQL; no external LLM")
    path=ROOT/"evaluation"
    (path/"results.json").write_text(json.dumps(dict(metrics=metrics,cases=details),ensure_ascii=False,indent=2),encoding="utf-8")
    with (path/"results.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(details[0]));w.writeheader()
        for d in details: w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in d.items()})
    return metrics,details

if __name__=="__main__":
    m,d=evaluate();print(json.dumps(m,ensure_ascii=False,indent=2))
    for row in d:
        if not row["passed"]: print("FAIL",row["id"],row["actual_answer"])
