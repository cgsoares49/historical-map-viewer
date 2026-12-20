r"""Hamilcar: match the army end dates in 125/350 #63 and 125/000 #41 to the user's -232.4 (125/355 #46/#47 already changed by the user). Drafts only."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(open(HERE + r"\hamilcar232_files.py", encoding="utf-8").read().split("# ---------------------------------------------------------------- rings")[0])
for lo, e, new, out in (("350", 63, (-232.8, -232.4), "PAR350_125_hamilcar232end_draft.ASC"), ("000", 41, (-232.6, -232.4), "PAR000_125_hamilcar232end_draft.ASC")):
    L = load(M + r"\polareas\125\PAR%s.ASC" % lo); old = rng(L, e); assert len(old) == 1 and old[0][2] == ARMY_NAME, old
    L = par_set_ranges(L, e, [(new[0], new[1], ARMY_NAME, ARMY_COL)]); save(EXP + "\\" + out, L)
    A, B = X.parse_par_full(X.read_lines(M + r"\polareas\125\PAR%s.ASC" % lo)), X.parse_par_full(X.read_lines(EXP + "\\" + out))
    print(lo, "#%d" % e, old[0][:2], "->", new, "| entries", len(A), len(B), "| other entries unchanged", all(a == b for a, b in zip(A, B) if a["entryIndex"] != e or a is not next(x for x in A if x["entryIndex"] == e)))
