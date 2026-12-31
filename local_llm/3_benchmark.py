"""Same 100 reviews, sent 1, 5 and 15 at a time to a local model (Ollama)."""
import json, re, sys, time, subprocess, requests
MODEL, URL = "qwen3.5:4b", "http://localhost:11434/api/chat"
LABELS = ["changed", "defect", "taste", "price", "shipping", "wrong", "other"]
SYSTEM = """You label low-star grocery reviews with the ONE main reason the customer is unhappy.
changed: the customer says the same product or brand used to be better, or this order is worse than earlier ones
defect: the item itself is bad: stale, rancid, expired, mouldy, contaminated, badly made, or does not work
taste: the customer dislikes the taste, smell or texture, or it is weaker or different than they hoped
price: too expensive, or too little product for the money
shipping: arrived damaged, crushed, leaking, opened, late, or not at all
wrong: not what was ordered or described: wrong item, wrong count, misleading listing
other: no reason given, or a different reason such as ingredients, health or cooking time
If the product was better before, choose changed. If several fit, choose the one the customer stresses most."""
def clean(d): return (d["title"] + " | " + re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", d["text"])))[:1000]
def ask(batch):
    item = {"type": "object", "properties": {"id": {"type": "integer"}, "label": {"type": "string", "enum": LABELS}}, "required": ["id", "label"]}
    schema = {"type": "array", "items": item}       # the count is NOT forced, so skipped reviews show up
    msg = "Reviews:\n" + "\n".join(f"[{n}] {clean(d)}" for n, d in enumerate(batch, 1)) + \
          f"\n\nReturn a JSON array with exactly {len(batch)} item(s), one per review: id and label."
    r = requests.post(URL, timeout=600, json={"model": MODEL, "stream": False, "think": False, "format": schema, "keep_alive": "10m",
        "options": {"temperature": 0, "num_ctx": 8192, "num_predict": 40*len(batch)+60},
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": msg}]})
    r.raise_for_status(); return r.json()
def parse(txt, batch):
    """-> labels by review id, number of bad entries"""
    try: a = json.loads(txt)
    except ValueError: return {}, len(batch)
    out, bad = {}, 0
    for x in a:
        n = x.get("id")
        if isinstance(n, int) and 1 <= n <= len(batch) and batch[n-1]["id"] not in out and x.get("label") in LABELS: out[batch[n-1]["id"]] = x["label"]
        else: bad += 1
    return out, bad
def rss_gb():
    o = subprocess.run("ps -axo rss=,command= | grep -i '[o]llama'", shell=True, capture_output=True, text=True).stdout
    return sum(int(l.split()[0]) for l in o.splitlines())/1e6
if __name__ == "__main__":
    rows = [json.loads(l) for l in open("data/sample.jsonl")]
    ask(rows[:1])                                    # load the model first
    res = {}
    for size in (1, 5, 15):
        labels, bad, calls, mem = {}, 0, [], 0
        t0 = time.time()
        for i in range(0, len(rows), size):
            b = rows[i:i+size]; t = time.time(); j = ask(b); dt = time.time()-t
            o, k = parse(j["message"]["content"], b); labels.update(o); bad += k
            calls.append({"s": dt, "prompt_s": j.get("prompt_eval_duration", 0)/1e9, "gen_s": j.get("eval_duration", 0)/1e9,
                          "out_tokens": j.get("eval_count"), "in_tokens": j.get("prompt_eval_count"), "stop": j.get("done_reason")})
            if len(calls) % 5 == 1: mem = max(mem, rss_gb())
        tot = time.time()-t0
        res[size] = {"seconds": tot, "missing": 100-len(labels), "bad_entries": bad, "rss_gb": mem, "labels": labels, "calls": calls}
        print(size, f"{tot:.0f}s total, {tot/100:.2f}s/review, missing {100-len(labels)}, bad {bad}, rss {mem:.1f} GB", flush=True)
    ps = subprocess.run(["ollama", "ps"], capture_output=True, text=True).stdout; print(ps)
    json.dump(res, open("results/benchmark.json", "w"))
