r"""Hamilcar fix: in PAR 125/000 move the new wedge entry (#40) from after the Type-2 block to right after the base area #2,
so it no longer follows the dot entries (the renderer leaks the last dot's circle into the next active area).  Draft only."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(open(HERE + r"\hamilcar232_files.py", encoding="utf-8").read().split("# ---------------------------------------------------------------- rings")[0])   # helpers + tolerant locate_par
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
L = load(M + r"\polareas\125\PAR000.ASC"); loc = locate_par(L)
print("file order before:", [int(dec(L[loc[k]['start']])) for k in sorted(loc, key=lambda k: loc[k]['start'])][:6], "... #2 at", loc[2]['start'], "#40 at", loc[40]['start'], "first dot", min(loc[k]['start'] for k in loc if loc[k]['atype'] == 0))
a, b = loc[40]['start'], loc[40]['end']; blk = L[a:b + 1]; assert dec(blk[0]) == "40", blk[0]
at = loc[2]['end'] + 1; assert at < a
L2 = L[:at] + blk + L[at:a] + L[b + 1:]
save(EXP + r"\PAR000_125_hamilcar232fix_draft.ASC", L2)
E1, E2 = X.parse_par_full(X.read_lines(M + r"\polareas\125\PAR000.ASC")), X.parse_par_full(X.read_lines(EXP + r"\PAR000_125_hamilcar232fix_draft.ASC"))
print("entries", len(E1), "->", len(E2), "| order now:", [e["entryIndex"] for e in E2][:6], "... first dot at position", [e["areaType"] for e in E2].index(0), "| #40 at position", [e["entryIndex"] for e in E2].index(40))
print("content identical apart from order:", sorted(map(repr, E1)) == sorted(map(repr, E2)))
