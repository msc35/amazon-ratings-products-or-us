"""Accuracy on the 100 fresh reviews, batches of 5, first and clearer definitions."""
import importlib, json, math, time
b = importlib.import_module("3_benchmark"); from definitions_v2 import SYSTEM
rows = [json.loads(l) for l in open("data/sample2.jsonl")]
R = json.load(open("results/reference_labels2.json")); ref = {int(k): v for k, v in R["labels"].items()}; amb = set(R["ambiguous"]); out = {}
for name, s in (("v2", SYSTEM), ("v1", b.SYSTEM)):
    b.SYSTEM = s; P = {}; bad = 0; t = time.time()
    for i in range(0, 100, 5):
        o, k = b.parse(b.ask(rows[i:i+5])["message"]["content"], rows[i:i+5]); P.update(o); bad += k
    ok = [i for i in ref if P.get(i) == ref[i]]; n = len(ok); p = n/100; z = 1.96; c = (p+z*z/200)/(1+z*z/100); h = z*math.sqrt(p*(1-p)/100+z*z/40000)/(1+z*z/100)
    print(f"\n{name}: {n}/100 (about {c-h:.0%}-{c+h:.0%}), clear-cut {len(set(ok)-amb)}/{100-len(amb)}, old {sum(rows[i-1]['period']=='old' for i in ok)}/50 new {sum(rows[i-1]['period']=='new' for i in ok)}/50, missing {100-len(P)}, bad {bad}, {(time.time()-t)/100:.2f} s/review")
    for l in b.LABELS: print(f"  {l:9} ref {sum(v==l for v in ref.values()):2} model {sum(v==l for v in P.values()):2} right {sum(P.get(i)==l==ref[i] for i in ref)}")
    out[name] = P
json.dump(out, open("results/check2.json", "w"))
