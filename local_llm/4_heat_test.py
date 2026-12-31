"""Run batches of 5 non-stop for 12 minutes and compare speed per output/input token over time."""
import importlib, json, random, time
b = importlib.import_module("3_benchmark")
rows = [json.loads(l) for l in open("data/sample.jsonl")]; rng = random.Random(1); t0 = time.time(); log = []
while time.time()-t0 < 720:
    rng.shuffle(rows)
    for i in range(0, 100, 5):
        t = time.time(); j = b.ask(rows[i:i+5]); log.append((t-t0, time.time()-t, j["eval_count"]/(j["eval_duration"]/1e9)))
        if time.time()-t0 >= 720: break
json.dump(log, open("results/heat.json", "w"))
for m in range(0, 12, 2):
    x = [l for l in log if m*60 <= l[0] < (m+2)*60]
    print(f"min {m}-{m+2}: {sum(l[1] for l in x)/len(x)/5:.2f} s/review, {sum(l[2] for l in x)/len(x):.0f} tok/s, n={len(x)*5}")
