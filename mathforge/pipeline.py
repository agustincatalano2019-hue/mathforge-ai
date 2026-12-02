"""Benchmark and verifier-derived preference pairs; no model training claim."""
import argparse,json,csv,random,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from dataclasses import asdict
from statistics import mean
from .problems import generate,FAMILIES
from .solver import solve
from .verifier import verify
POLICIES=("heuristic","rounded","exact")
def run(n,seed,out):
    out.mkdir(parents=True,exist_ok=True)
    rows=[]; stats=defaultdict(Counter);pairs=[];dataset=[]
    seen=set()
    for p in generate(n,seed):
        # Split by canonical problem content, ensuring duplicate prompts never cross splits.
        fingerprint=hashlib.sha256((p.family+json.dumps(p.params,sort_keys=True)).encode()).hexdigest()
        split="test" if int(fingerprint[:8],16)%5==0 else "train"
        dataset.append({**asdict(p),"fingerprint":fingerprint,"split":split})
        answers={}
        for policy in POLICIES:
            answer=solve(p,policy);verdict=verify(p.expected,answer,p.kind);answers[policy]=(answer,verdict.accepted)
            stats[policy,p.family]["total"]+=1;stats[policy,p.family]["correct"]+=int(verdict.accepted)
            rows.append(dict(id=p.id,family=p.family,split=split,policy=policy,answer=json.dumps(answer),accepted=int(verdict.accepted),reason=verdict.reason))
        if split=="train" and fingerprint not in seen and answers["exact"][1]:
            seen.add(fingerprint)
            for policy in ("heuristic","rounded"):
                if not answers[policy][1]:
                    pairs.append(dict(problem_id=p.id,prompt=p.prompt,chosen=json.dumps(answers["exact"][0]) if isinstance(answers["exact"][0],list) else answers["exact"][0],rejected=json.dumps(answers[policy][0]) if isinstance(answers[policy][0],list) else answers[policy][0],family=p.family,kind=p.kind,rejected_policy=policy))
    summary={"seed":seed,"problems":len(dataset),"decisions":len(rows),"preference_pairs":len(pairs),"split_counts":dict(Counter(p["split"] for p in dataset)),"policies":{}}
    for policy in POLICIES:
        groups={f:stats[policy,f]["correct"]/stats[policy,f]["total"] for f in FAMILIES}
        summary["policies"][policy]={"accuracy":mean(groups.values()),"by_family":groups}
    summary["heldout_accuracy"]={m:mean(r["accepted"] for r in rows if r["policy"]==m and r["split"]=="test") for m in POLICIES} if summary["split_counts"].get("test") else {}
    for name,items in (("dataset.jsonl",dataset),("preferences_train.jsonl",pairs)):
        with (out/name).open("w") as f:
            for item in items:f.write(json.dumps(item)+"\n")
    with (out/"decisions.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    return summary
def main():
    p=argparse.ArgumentParser();p.add_argument("--n",type=int,default=200);p.add_argument("--seed",type=int,default=42);p.add_argument("--out",type=Path,default=Path("results"));a=p.parse_args();print(json.dumps(run(a.n,a.seed,a.out),indent=2))
if __name__=="__main__":main()
