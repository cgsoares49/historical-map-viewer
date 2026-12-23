"""sag230: add two cities for the -230 Saguntum cell: Saguntum/Arse (125/355) and Rhode (130/000).
Drafts go to the MAIN exports folder (user applies via copy_sag230.ps1). Never writes C:\\My stuff\\mapper."""
import os, sys
M = r"C:\My stuff\mapper"
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"

# (tile, cit path, FN, offset, entry number, lon, lat, instances[(start, stop, name)], D names, N, O, Q)
SAG = dict(tile="125/355", cit=M + r"\cities\125\CIT355.TXT", fn=14, os=1046, entry=1154, lon=-0.2772475, lat=39.678125,
           inst=[(-550.5, 9999.0, "Saguntum")], names="Saguntum/Arse", n="-550.5", o="9999")
RHO = dict(tile="130/000", cit=M + r"\cities\130\CIT000.TXT", fn=4, os=1047, entry=1155, lon=3.173819, lat=42.264882,
           inst=[(-475.5, -44.0, "Rhode"), (-44.0, 9999.0, "Roses")], names="Rhode/Rhoda/Roses", n="-475.5", o="9999")
SAG["q"] = ("Iberian town of the Edetani (Iberian name Arse; Latin Saguntum; Greek Zakantha) on the hill of Sagunto above the Palancia plain; "
            "legends of Zakynthian or Ardean founders are not taken as real (Wiki); Rome makes an agreement (friendship / deditio in fidem, probably not "
            "a full foedus) with the city, dated -231 to -227 and sometimes put in -230, some time before 221-219 (NCAH VII.2 ch 9; NCAH VIII.2 pp 22-30); "
            "Hannibal besieges and takes it after about 8 months in 219, the trigger of the Second Punic War; refounded by Rome as Saguntum; later Murviedro, "
            "now Sagunto; start (Edetani 6C settlement, Wiki), stop = present and name changes guessed; coords = user-selected (Pleiades-type 39.678125 N, 0.2772475 W) "
            "(Wiki 'Sagunto' 12/23/26)")
RHO["q"] = ("Greek port in the Gulf of Roses, about 40 km N of Emporion; Strabo says founded by Rhodians (disputed), later held by Massalia; Emporion's neighbor "
            "and rival; Roman consul Cato lands at Rhode in -195 and Greek autonomy wanes after; Roman Rhoda; modern Roses (Girona); start, stop and name changes guessed "
            "(sources range from the 8C BC tradition to a 5C-4C archaeological Greek town); coords = user-selected 42.264882 N, 3.173819 E "
            "(Wiki 'Roses, Girona' not read; ancient-greece.org 'Roses Spain' 12/23/26)")


def fmt_range_355(a, b):   # CIT355 style: 'a  ,  b' no padding
    return "%.1f  ,  %.1f" % (a, b)


def fmt_range_130(a, b):   # CIT000 (130) style: two spaces, '  ,    ' padding
    return "  %.1f  ,    %.1f" % (a, b)


def build_entry(d, style):
    if style == "355":
        L = [" %d" % d["fn"], "%d" % len(d["inst"])]
        for a, b, nm in d["inst"]:
            L += [fmt_range_355(a, b), nm, "%d" % d["os"], " 1", "  7 "]
        L += ["1", "%s\t%s" % (repr(d["lon"]), repr(d["lat"]))]
    else:
        L = ["  %d " % d["fn"], "   %d " % len(d["inst"])]
        for a, b, nm in d["inst"]:
            L += [fmt_range_130(a, b), nm, " %d " % d["os"], "  1 ", "   7 "]
        L += ["1", "%s\t%s" % (repr(d["lon"]), repr(d["lat"]))]
    return ("\r\n".join(L) + "\r\n").encode("latin1")


def draft(d, style, outname):
    raw = open(d["cit"], "rb").read()
    assert raw.endswith(b"\r\n\x1a"), "unexpected tail"
    nl = raw.index(b"\r\n")
    head = raw[:nl]                       # count line
    cnt = int(head.strip())
    assert cnt == d["fn"] - 1, (cnt, d["fn"])
    newhead = (b" %d" % (cnt + 1)) if style == "355" else (b" %d " % (cnt + 1))
    assert head == (b" %d" % cnt if style == "355" else b" %d " % cnt), head
    body = raw[nl:-1] + build_entry(d, style) + b"\x1a"
    out = newhead + body
    p = os.path.join(EXP, outname); open(p, "wb").write(out)
    return p, raw, out


def tsvs():
    def city_row(d):
        c = [d["entry"], d["tile"], d["tile"], d["names"], d["os"], d["lon"], d["lat"], "", "", "", d["lon"], d["lat"], "", d["n"], d["o"], "Wiki 12/23/26", d["q"]]
        return "\t".join("" if x == "" else str(x) for x in c)
    open(os.path.join(EXP, "cities_rows_sag230.tsv"), "w", encoding="utf-8", newline="").write(city_row(SAG) + "\r\n" + city_row(RHO) + "\r\n")

    def card(d):
        c = [d["tile"], d["fn"], d["lon"], d["lat"], len(d["inst"])]
        for a, b, nm in d["inst"]:
            c += [("%g" % a), ("%g" % b), nm, d["os"], 1, 7]
        return "\t".join(str(x) for x in c)
    open(os.path.join(EXP, "cards_row_sag230_125_355.tsv"), "w", encoding="utf-8", newline="").write(card(SAG) + "\r\n")
    open(os.path.join(EXP, "cards_row_sag230_130_000.tsv"), "w", encoding="utf-8", newline="").write(card(RHO) + "\r\n")


if __name__ == "__main__":
    for nm in ("CIT355_125_sag230_draft.TXT", "CIT000_130_sag230_draft.TXT", "cities_rows_sag230.tsv", "cards_row_sag230_125_355.tsv", "cards_row_sag230_130_000.tsv", "copy_sag230.ps1"):
        assert not os.path.exists(os.path.join(EXP, nm)), "name collision: " + nm
    p1, r1, o1 = draft(SAG, "355", "CIT355_125_sag230_draft.TXT")
    p2, r2, o2 = draft(RHO, "130", "CIT000_130_sag230_draft.TXT")
    tsvs()
    print("drafts:", p1, len(r1), "->", len(o1), "|", p2, len(r2), "->", len(o2))
