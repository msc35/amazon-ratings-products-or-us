"""Label data/night.jsonl in batches of 5. Every batch is saved at once; running it again continues where it stopped.
Usage: python3 9_night_run.py [HH:MM start time]    Stop: create a file called STOP in this folder.
Start before the set time: create a file called START."""
import datetime, importlib, json, os, sys, time, requests
b = importlib.import_module("3_benchmark"); from definitions_v2 import SYSTEM; b.SYSTEM = SYSTEM
OUT, LIMIT = "results/night_labels.jsonl", int(os.environ.get("LIMIT", 0))
def say(*a): print(datetime.datetime.now().strftime("%d %b %H:%M:%S"), *a, flush=True)
if len(sys.argv) > 1:
    h, m = map(int, sys.argv[1].split(":")); now = datetime.datetime.now(); start = now.replace(hour=h, minute=m, second=0)
    if start < now: start += datetime.timedelta(days=1)
    say("waiting until", start)
    while datetime.datetime.now() < start and not (os.path.exists("STOP") or os.path.exists("START")): time.sleep(20)
def ask(batch):
    for wait in (5, 15, 60, 120, 300, 600):          # Ollama closed or busy: wait and try again
        try: return b.parse(b.ask(batch)["message"]["content"], batch)[0]
        except requests.RequestException as e: say("retry:", type(e).__name__); time.sleep(wait)
    sys.exit("Ollama is not answering; run again to continue")
done = set()
if os.path.exists(OUT):
    good = []
    for l in open(OUT):
        try: done.add(json.loads(l)["id"]); good.append(l if l.endswith("\n") else l+"\n")
        except ValueError: pass                      # half-written last line
    open(OUT+".tmp", "w").writelines(good); os.replace(OUT+".tmp", OUT)
rows = [r for r in map(json.loads, open("data/night.jsonl")) if r["id"] not in done]
say("already done", len(done), "left", len(rows)); t0 = time.time(); n = 0
with open(OUT, "a") as f:
    for i in range(0, len(rows), 5):
        if os.path.exists("STOP"): say("STOP file found"); break
        if LIMIT and n >= LIMIT: break
        x = rows[i:i+5]; o = ask(x)
        for r in x:
            if r["id"] not in o: o.update(ask([r]))   # skipped by the model: ask once more alone
            f.write(json.dumps({"id": r["id"], "period": r["period"], "label": o.get(r["id"])})+"\n")
        f.flush(); os.fsync(f.fileno()); n += len(x)
        if n % 250 == 0: say(n, "done,", f"{(time.time()-t0)/n:.2f} s/review,", f"{(len(rows)-n)*(time.time()-t0)/n/3600:.1f} h left")
say("finished this run:", n)
