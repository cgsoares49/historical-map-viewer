"""Query the WHE API for Quick-Look names that are not in refs.json at all. READ-ONLY w.r.t. refs.json.
Default: your own rows. With --cliopatria: Cliopatria rows (id>=10000000), output quicklook_whe_candidates_cliopatria.csv.
Output: exports/quicklook_whe_candidates.csv (name,type,matched,url,title,score). Reuses whe_api_audit's search + matching rules."""
import sys, os, re, csv, json, glob, time
sys.stdout.reconfigure(encoding="utf-8")
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, M); import whe_api_audit as W
from concurrent.futures import ThreadPoolExecutor
CLI = "--cliopatria" in sys.argv
refs = json.load(open(os.path.join(M, "refs.json"), encoding="utf-8"))
names = {}
for f in glob.glob(os.path.join(M, "exports", "quicklook_proto", "data", "b*.json")):
    for x in json.load(open(f, encoding="utf-8"))["rows"]:
        if x[2] in "PTC" and ((x[0] >= 10000000) if CLI else (x[0] < 10000000)): names.setdefault(x[1].strip(), set()).add(x[2])
bad = lambda n: not n or re.match(r"^(army|navy|naval|fleet|civil war|clan warfare|unknown|xxx|\(|\d)", n.lower())
todo = sorted(n for n in names if n.lower() not in refs and not bad(n))
print(len(todo), "names to query", flush=True)
out = os.path.join(M, "exports", "quicklook_whe_candidates_cliopatria.csv" if CLI else "quicklook_whe_candidates.csv")
t0 = time.time(); done = 0; rows = []
import threading
_lock = threading.Lock(); _next = [0.0]; MIN_GAP = 1.1   # hard global cap: request starts at least 1.1 s apart (WHE asked for max 1 req/s)
def throttle():
    with _lock:
        now = time.time(); wait = _next[0] - now
        if wait > 0: time.sleep(wait)
        _next[0] = max(now, _next[0]) + MIN_GAP
def work(n):
    throttle()
    url, title, score = W.search_whe(n.lower())
    err = isinstance(score, str)
    return [n, "".join(sorted(names[n])), "yes" if (not err and url and W.titles_match(n.lower(), title)) else "no", url or "", title or "", score if score is not None else ""]
with ThreadPoolExecutor(max_workers=2) as ex:
    for r in ex.map(work, todo):
        rows.append(r); done += 1
        if done % 100 == 0:
            print(done, "done", round(time.time() - t0), "s", sum(1 for x in rows if x[2] == "yes"), "matched", flush=True)
with open(out, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["name", "types", "matched", "url", "title", "score"]); w.writerows(rows)
print("DONE", len(rows), "queried;", sum(1 for x in rows if x[2] == "yes"), "matched;", sum(1 for x in rows if str(x[5]).startswith("ERROR")), "errors ->", out, flush=True)
