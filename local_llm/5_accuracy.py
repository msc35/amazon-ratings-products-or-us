import json, math, collections
R = json.load(open("results/reference_labels.json")); ref = {int(k): v for k, v in R["labels"].items()}; amb = set(R["ambiguous"])
B = json.load(open("results/benchmark.json")); per = {json.loads(l)["id"]: json.loads(l)["period"] for l in open("data/sample.jsonl")}
def ci(k, n, z=1.96):
    p = k/n; c = (p+z*z/2/n)/(1+z*z/n); h = z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n); return f"{c-h:.0%}-{c+h:.0%}"
P = {s: {int(k): v for k, v in B[s]["labels"].items()} for s in B}
print("always 'taste':", sum(v == "taste" for v in ref.values()))
for s, p in P.items():
    ok = {i for i in ref if p.get(i) == ref[i]}; cl = [i for i in ref if i not in amb]
    print(f"\nbatch {s}: {len(ok)}/100 ({ci(len(ok),100)}); clear-cut {len(ok&set(cl))}/{len(cl)}; old {sum(per[i]=='old' for i in ok)}/50 new {sum(per[i]=='new' for i in ok)}/50")
    for c in ["changed","defect","taste","price","shipping","wrong","other"]:
        t = [i for i in ref if ref[i]==c]; m = [i for i in p if p[i]==c]; h = len(ok & set(t)); print(f"  {c:9} ref {len(t):2} model {len(m):2} right {h}")
    print("  misses", [(i, ref[i], p.get(i)) for i in ref if i not in ok])
    print("  call s", [round(c["s"],1) for c in B[s]["calls"]][:8], collections.Counter(c["stop"] for c in B[s]["calls"]))
