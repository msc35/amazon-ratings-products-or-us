"""16,000 random 1-2 star grocery reviews (8,000 from 2014-16, 8,000 from 2021-23), old and new alternating.
Same slice method as 1_sample.py, up to 4 per period per slice and one per user. No user ids are saved."""
import json, random, datetime, requests
from concurrent.futures import ThreadPoolExecutor
URL = ("https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/resolve/main/"
       "raw/review_categories/Grocery_and_Gourmet_Food.jsonl")
CHUNK, N, CAP = 400_000, 8000, 4
PERIODS = {"old": range(2014, 2017), "new": range(2021, 2024)}
rng = random.Random(7); s = requests.Session()
size = int(s.get(URL, headers={"Range": "bytes=0-0"}, timeout=60).headers["Content-Range"].split("/")[1])
used = {json.loads(l)["text"] for f in ("data/sample.jsonl", "data/sample2.jsonl") for l in open(f)}
def fetch(a):
    for _ in range(5):
        try:
            r = requests.get(URL, headers={"Range": f"bytes={a}-{a+CHUNK-1}"}, timeout=60)
            if r.status_code == 206: return r.content.split(b"\n")[1:-1]
        except requests.RequestException: pass
    return []
picked, users, slices = {p: [] for p in PERIODS}, set(), 0
with ThreadPoolExecutor(6) as ex:
    while any(len(v) < N for v in picked.values()) and slices < 6000:
        for lines in ex.map(fetch, [rng.randrange(size-CHUNK) for _ in range(60)]):
            slices += 1; cand = {p: [] for p in PERIODS}
            for l in lines:
                d = json.loads(l)
                if d["rating"] > 2 or not d["text"].strip() or d["text"] in used: continue
                t = datetime.datetime.fromtimestamp(d["timestamp"]/1000, datetime.timezone.utc)
                for p, yrs in PERIODS.items():
                    if t.year in yrs: cand[p].append((d, t))
            for p, c in cand.items():
                rng.shuffle(c); n = 0
                for d, t in c:
                    if n == CAP or len(picked[p]) >= N: break
                    if d["user_id"] in users or d["text"] in used: continue
                    users.add(d["user_id"]); used.add(d["text"]); n += 1
                    picked[p].append({"period": p, "month": t.strftime("%Y-%m"), "rating": d["rating"], "verified": d["verified_purchase"],
                                      "parent_asin": d["parent_asin"], "title": d["title"], "text": d["text"]})
for v in picked.values(): rng.shuffle(v)
rows = [x for pair in zip(picked["old"], picked["new"]) for x in pair]
with open("data/night.jsonl", "w") as f:
    for i, x in enumerate(rows, 1): f.write(json.dumps({"id": i, **x}, ensure_ascii=False)+"\n")
print(len(rows), "slices", slices, {p: len(v) for p, v in picked.items()})
