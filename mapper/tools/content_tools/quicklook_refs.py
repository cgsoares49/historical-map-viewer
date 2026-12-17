"""Writes exports/quicklook_proto/data/refs.json from MAPPER's refs.json: {lowercase name: [WHE url|"", Wikipedia url|""]}.
Run after quicklook_build.py (which wipes data/*.json) - cheap, no master read."""
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
src = json.load(open(os.path.join(R, "refs.json"), encoding="utf-8"))
out = {}
for k, v in src.items():
    whe = next((u for u in v if "worldhistory.org" in u), ""); wik = next((u for u in v if "wikipedia.org" in u), "")
    if whe or wik: out[k.lower()] = [whe, wik]
p = os.path.join(R, "exports", "quicklook_proto", "data", "refs.json")
json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(out), "names;", sum(1 for x in out.values() if x[0]), "with WHE;", os.path.getsize(p), "bytes")
