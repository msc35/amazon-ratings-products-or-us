"""Share of each reason among 1-2 star grocery reviews, 2014-16 vs 2021-23, with checks for review length and verified purchases."""
import json, math, collections as C
rows = {x["id"]: x for x in map(json.loads, open("data/night.jsonl"))}
r = [{**rows[x["id"]], "label": x["label"]} for x in map(json.loads, open("results/night_labels.jsonl"))]
for x in r: x["len"] = len(x["title"]) + len(x["text"])
def table(name, s):
    o = [x["label"] for x in s if x["period"] == "old"]; n = [x["label"] for x in s if x["period"] == "new"]
    co, cn = C.Counter(o), C.Counter(n); print(f"\n{name}: old n={len(o)} new n={len(n)}")
    for l in ("changed", "defect", "taste", "price", "shipping", "wrong", "other"):
        a, b = co[l]/len(o), cn[l]/len(n); h = 1.96*math.sqrt(a*(1-a)/len(o)+b*(1-b)/len(n))
        print(f"  {l:9} {a:6.1%} {b:6.1%} {100*(b-a):+5.1f} ±{100*h:.1f}")
table("all", r)
table("reason given (without 'other')", [x for x in r if x["label"] != "other"])
table("verified only", [x for x in r if x["verified"]])
for p in ("old", "new"):
    l = sorted(x["len"] for x in r if x["period"] == p); print(p, "median length", l[len(l)//2])
for lo, hi in ((0, 100), (100, 300), (300, 10**9)): table(f"length {lo}-{hi}", [x for x in r if lo <= x["len"] < hi])
