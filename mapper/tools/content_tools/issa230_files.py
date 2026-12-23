r"""-230.4 Teuta's fleet Rhizon -> Issa (illyria0230_3a 130/018, 3b 130/012): POL/PAR drafts on current canonical + digin + transients row + package issa230.  (Siege illyria0230_4 is drawn by the USER later.)"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pickle
from agron232_layers import X, EXP, Polygon
from par_pol_range_edit import load, save
from event_package import package
M = r"C:\My stuff\mapper"; W = (-230.4, -230.3); NAV = ("Illyrian Kingdom - Naval expedition", 12); T0, DATE = 6204, "12/23/26"
R = pickle.load(open(HERE + r"\issa230_rings.pkl", "rb"))
NEW = [("illyria0230_3a", ("130", "018"), R["fa"]), ("illyria0230_3b", ("130", "012"), R["fb"])]
ids = {}; files = []
for nm, (la, lo), ring in NEW:
    src = M + r"\pols\%s\POL%s.PRN" % (la, lo)
    if (la, lo) == ("130", "018"): src = EXP + r"\POL018_130_atin230_draft.PRN"      # build on top of atin230 (apply atin230 FIRST)
    raw = open(src, "rb").read(); A = X.parse_cst_pol_full(X.read_lines(src))
    end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"; body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); cnt = int(body[0]); assert cnt == len(A) == max(A), (cnt, len(A))
    cnt += 1; body += [b" 1             %d " % cnt, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
    body[0] = body[0].replace(str(len(A)).encode(), str(cnt).encode(), 1); out = "POL%s_%s_issa230_draft.PRN" % (lo, la); open(EXP + "\\" + out, "wb").write(b"\r\n".join(body) + end)
    B = X.parse_cst_pol_full(X.read_lines(EXP + "\\" + out)); d_ = open(EXP + "\\" + out, "rb").read()
    print("POL %s/%s %d -> %d | old unchanged %s | new #%d %d pts match %s | range %s | bareLF %d | ctrl-Z %s (src %s)" % (la, lo, len(A), len(B), all(A[k] == B[k] for k in A), cnt, len(B[cnt]["points"]), [tuple(round(v, 4) for v in p) for p in B[cnt]["points"]] == [tuple(p) for p in ring], B[cnt]["dateRanges"], d_.count(b"\n") - d_.count(b"\r\n"), d_.endswith(b"\x1a"), raw.endswith(b"\x1a")))
    sp = M + r"\polareas\%s\PAR%s.ASC" % (la, lo); spsrc = EXP + r"\PAR018_130_atin230_draft.ASC" if (la, lo) == ("130", "018") else sp; lines = load(spsrc); E = X.parse_par_full(X.read_lines(spsrc)); pc = len(E); assert max(e["entryIndex"] for e in E) == pc
    first = [i for i, l in enumerate(lines) if l.strip()][0]; assert lines[first].strip() == str(pc).encode()
    lines = list(lines); lines[first] = lines[first].replace(str(pc).encode(), str(pc + 1).encode(), 1); pc += 1
    lines += [b" %d " % pc, b"   1", b" 1 ", b"%.1f   ,   %.1f" % W, NAV[0].encode(), b"%d" % NAV[1], b" 1 ", b"   %d  ,  0" % (1000 + cnt)]
    po = "PAR%s_%s_issa230_draft.ASC" % (lo, la); save(EXP + "\\" + po, lines)
    Eb = X.parse_par_full(X.read_lines(EXP + "\\" + po)); d_ = open(EXP + "\\" + po, "rb").read(); e = Eb[-1]
    print("PAR %s/%s %d -> %d | changed existing %s | new #%d refs %s ranges %s | bareLF %d | ctrl-Z %s" % (la, lo, len(E), len(Eb), [a["entryIndex"] for a, b in zip(E, Eb) if a != b], e["entryIndex"], e["polyRefs"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"]], d_.count(b"\n") - d_.count(b"\r\n"), d_.endswith(b"\x1a")))
    ids[nm] = (la, lo, cnt, pc)
    open(EXP + "\\" + nm + ".txt", "w", newline="").write("%d\n" % len(ring) + "".join("%.4f , %.4f\n" % q for q in ring))
    files += [(out, sp.replace("polareas", "pols").replace("PAR", "POL").replace(".ASC", ".PRN"), "%s/%s: NEW POL %d (%s, %d pts, transient window)" % (la, lo, cnt, nm, len(ring))),
              (po, sp, "%s/%s: NEW PAR #%d 'Illyrian Kingdom - Naval expedition' (offset 12) -230.4..-230.3, at the physical end; no other change" % (la, lo, pc))]
for nm, _, _ in NEW: files.append((nm + ".txt", M + r"\digin files\%s.txt" % nm, "digin backup"))
desc = "naval exp of Illyrian lembi (Teuta) from Rhizon across to Issa (guess route)"; cells = []
for nm, _, _ in NEW: la, lo, p, a = ids[nm]; cells += ["%s/%d" % (la, int(lo)), str(p), str(a)]
open(EXP + r"\transients_row_issa230.tsv", "w", newline="", encoding="utf-8").write("\t".join([str(T0), DATE, "illyria0230_3a&b", str(W[0]), str(W[1]), desc] + cells) + "\r\n")
package("issa230", files, [("transients sheet: 1 NEW row (#6204)", "ancient index.xlsx > transients: paste after #6203 (the illy230 rows #6200-6203 come first)", "transients_row_issa230.tsv")],
        ["Fleet only: the Issa siege (illyria0230_4, -230.3..-229.2, 130/012) is drawn by the user later. Actions row A 13191 (illyria0230_3a&b, 130/18 + 130/12) already matches these two pieces.", "Fleet: 233 km, 6.8 km wide; chord at lon 18.0 shared by both pieces."])
import hashlib, re
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest().upper()
ps = open(EXP + r"\copy_issa230.ps1", encoding="utf-8").read()
for tgt, dr in ((M + r"\polareas\130\PAR018.ASC", EXP + r"\PAR018_130_atin230_draft.ASC"), (M + r"\pols\130\POL018.PRN", EXP + r"\POL018_130_atin230_draft.PRN")):
    ps, k = re.subn(r"(Dst='%s'; Base=')[0-9A-F]{64}" % re.escape(tgt), r"\g<1>" + sha(dr), ps); assert k == 1, tgt
open(EXP + r"\copy_issa230.ps1", "w", newline="", encoding="utf-8").write(ps)
mf = EXP + r"\issa230_manifest.txt"; t = open(mf, encoding="utf-8").read().replace("1) RUN", "ORDER: apply package atin230 FIRST (both change 130/018 PAR018 + POL018; this one is built on top of it and skips with 'canonical changed' if atin230 is not applied yet).\r\n\r\n1) RUN", 1)
open(mf, "w", newline="", encoding="utf-8").write(t)
print(ids); print(open(EXP + r"\transients_row_issa230.tsv").read())
