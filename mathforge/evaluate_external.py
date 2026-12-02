"""Score external model predictions against a held-out JSONL dataset.

Input predictions: {"id": "...", "answer": "1/2"} or an array of strings.
No network access, no model execution.
"""
import argparse,json
from pathlib import Path
from collections import Counter,defaultdict
from .verifier import verify
def load(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
def score(dataset,predictions):
    gold={p["id"]:p for p in dataset if p["split"]=="test"}
    index={}
    for p in predictions:
        if p["id"] not in gold:raise ValueError(f"unexpected ID: {p['id']}")
        if p["id"] in index:raise ValueError(f"duplicate ID: {p['id']}")
        index[p["id"]]=p["answer"]
    counts=Counter();families=defaultdict(Counter)
    for key,p in gold.items():
        verdict=verify(p["expected"],index[key],p["kind"]) if key in index else None
        reason=verdict.reason if verdict else "missing"
        counts[reason]+=1;families[p["family"]][reason]+=1
    total=len(gold)
    return {"total":total,"submitted":len(index),"accuracy":counts["exact_match"]/total if total else None,
            "coverage":len(index)/total if total else None,"counts":dict(counts),"families":{k:dict(v) for k,v in families.items()}}
def main():
    p=argparse.ArgumentParser();p.add_argument("predictions",type=Path);p.add_argument("--dataset",type=Path,default=Path("results/dataset.jsonl"));a=p.parse_args()
    print(json.dumps(score(load(a.dataset),load(a.predictions)),indent=2))
if __name__=="__main__":main()
