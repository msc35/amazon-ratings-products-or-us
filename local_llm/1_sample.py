"""Random sample of 1-2 star grocery reviews: 50 from 2014-2016, 50 from 2021-2023.
Reads small random slices of the 6 GB file over HTTP; the file is never downloaded."""
import json, os, random, sys, datetime, requests
SEED, OUT = (int(sys.argv[1]), sys.argv[2]) if len(sys.argv) > 2 else (42, "data/sample.jsonl")
# reviews already used in the first trial are never picked again
used = {json.loads(l)["text"] for l in open("data/sample.jsonl")} if OUT != "data/sample.jsonl" and os.path.exists("data/sample.jsonl") else set()
URL = ("https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/resolve/main/"
       "raw/review_categories/Grocery_and_Gourmet_Food.jsonl")
CHUNK, PER_PERIOD = 400_000, 50
PERIODS = {"old": range(2014, 2017), "new": range(2021, 2024)}
rng = random.Random(SEED)
s = requests.Session()
r = s.get(URL, headers={"Range": "bytes=0-0"}, timeout=60); r.raise_for_status()
size = int(r.headers["Content-Range"].split("/")[1])
picked, users, chunks = {p: [] for p in PERIODS}, set(), 0
while any(len(v) < PER_PERIOD for v in picked.values()) and chunks < 400:
    a = rng.randrange(size - CHUNK); chunks += 1
    r = s.get(URL, headers={"Range": f"bytes={a}-{a+CHUNK-1}"}, timeout=60)
    assert r.status_code == 206, r.status_code
    lines = r.content.split(b"\n")[1:-1]           # first/last lines are cut
    cand = {p: [] for p in PERIODS}
    for l in lines:
        d = json.loads(l)
        if d["rating"] > 2 or not d["text"].strip() or d["text"] in used: continue
        y = datetime.datetime.fromtimestamp(d["timestamp"]/1000, datetime.timezone.utc).year
        for p, yrs in PERIODS.items():
            if y in yrs and d["user_id"] not in users: cand[p].append((d, y))
    for p, c in cand.items():                      # at most 2 per slice, one per user
        rng.shuffle(c); n = 0
        for d, y in c:
            if n == 2 or len(picked[p]) >= PER_PERIOD: break
            if d["user_id"] in users: continue
            users.add(d["user_id"]); n += 1
            picked[p].append({"period": p, "year": y, "rating": d["rating"], "title": d["title"], "text": d["text"]})
rows = picked["old"] + picked["new"]; rng.shuffle(rows)
with open(OUT, "w") as f:
    for i, x in enumerate(rows, 1): f.write(json.dumps({"id": i, **x}, ensure_ascii=False) + "\n")
print(len(rows), {p: len(v) for p, v in picked.items()}, "slices", chunks, "MB read", chunks*CHUNK/1e6)
