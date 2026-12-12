# Created and owned by Shoukhin.
"""Audit declared incremental restore chains without touching backups."""
import argparse,json

def ident(x):
    if not isinstance(x,str) or not x.strip() or len(x)>200:raise ValueError("invalid identifier")
    return x

def audit(d):
    if not isinstance(d,dict):raise ValueError("object required")
    records=d.get("backups");targets=d.get("targets")
    if not isinstance(records,list) or len(records)>100000 or not isinstance(targets,list) or not 1<=len(targets)<=1000:raise ValueError("invalid inventory")
    table={}
    for r in records:
        if not isinstance(r,dict):raise ValueError("invalid record")
        i=ident(r.get("id"));dataset=ident(r.get("dataset"));t=r.get("captured_at");kind=r.get("kind");parent=r.get("parent");v=r.get("verified")
        if i in table or type(t) is not int or not 0<=t<=2**63-1 or type(v) is not bool:raise ValueError("invalid or duplicate record")
        if kind=="full" and parent is None:pass
        elif kind=="incremental":parent=ident(parent)
        else:raise ValueError("invalid backup kind or parent")
        table[i]=(dataset,t,kind,parent,v)
    names=[ident(x) for x in targets]
    if len(names)!=len(set(names)):raise ValueError("duplicate target")
    rows=[];steps=0
    for target in sorted(names):
        chain=[];cur=target;seen=set();child=None;reason=None
        while cur is not None:
            steps+=1
            if steps>1000000:raise ValueError("chain inspection budget exceeded")
            if cur in seen:reason="cycle";break
            if cur not in table:reason="missing_record";break
            seen.add(cur);dataset,t,kind,parent,verified=table[cur]
            if child is not None:
                if dataset!=child[0]:reason="dataset_mismatch";break
                if t>=child[1]:reason="invalid_chronology";break
            if not verified:reason="unverified_record";break
            chain.append(cur);child=(dataset,t);cur=parent
        rows.append({"target":target,"chain":list(reversed(chain)),"passed":reason is None,"blocker":reason,"blocked_at":cur if reason else None})
    return {"targets":rows,"passed":all(x["passed"] for x in rows)}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("file");a=p.parse_args()
    try:
        with open(a.file,encoding="utf-8") as stream:r=audit(json.load(stream))
        print(json.dumps(r,indent=2,allow_nan=False));return 0 if r['passed'] else 1
    except (OSError,ValueError,OverflowError,RecursionError):p.error("invalid input inventory")
if __name__=="__main__":raise SystemExit(main())
