r"""
overnight_update.py -- run the whole "new content -> ready to deploy" chain unattended.

    python tools\overnight_update.py --content-end=-231
    python tools\overnight_update.py --content-end=-231 --dry-run      # preflight + detect only, changes nothing
    python tools\overnight_update.py --content-end=-231 --resume       # continue an interrupted run

Stages (stops at the first failure, restores the hatch flag, writes exports\overnight_logs\report_*.txt):
  1 preflight   memory / disk / OneDrive warning / git sanity
  2 detect      canonical roots changed since the master was last rebuilt (+ Cities)
  3 version     stamp version.json (data = today, contentEnd = --content-end); app date untouched
  4 master      back up master, regenerate_full_master.py --names-file (batch merge), verify rows
  5 quicklook   quicklook_build.py + quicklook_refs.py, verify index.json
  6 geodata     hatch flag -> false, the 5 geodata scripts, diff-size sanity check
  7 commit      git add the 6 data files BY NAME, commit, push, verify remote hash
  8 dist        build dist\mapper + dist\quicklook, verify every file byte for byte, restore hatch flag
Ends by printing the two wrangler lines -- the deploy itself stays with the user (login lives in their terminal).

Always operates on the MAIN checkout (paths below are fixed), wherever this file lives.
Never writes C:\My stuff\mapper (canonical).  Never runs deploy.ps1 (its `git add mapper/` sweeps scratch).
"""
import os, sys, re, json, time, shutil, hashlib, argparse, subprocess, ctypes, datetime, traceback
from collections import Counter

REPO = r"C:\My stuff\ClaudeTest"
MAPPER = os.path.join(REPO, "mapper")
TOOLS = os.path.join(MAPPER, "tools")
CANON = r"C:\My stuff\mapper"
EXPORTS = os.path.join(MAPPER, "exports")
LOGDIR = os.path.join(EXPORTS, "overnight_logs")
STATE = os.path.join(EXPORTS, "overnight_state.json")
MASTER = os.path.join(EXPORTS, "cliopatria_master.geojsonl")
QL_SRC = os.path.join(EXPORTS, "quicklook_proto")
DIST = os.path.join(REPO, "dist")
RENDERER = os.path.join(MAPPER, "js", "renderer.js")
VERSION = os.path.join(MAPPER, "version.json")
DATA_FILES = ["mapper/geodata.csv", "mapper/js/geodata.js", "mapper/js/city_data.js",
              "mapper/city_locations.csv", "mapper/city_aliases.csv", "mapper/version.json"]
STAGES = ["preflight", "detect", "version", "master", "quicklook", "geodata", "commit", "dist"]
TRAILER = "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"

sys.path.insert(0, MAPPER)
LOG = None


def log(msg=""):
    line = f"[{datetime.datetime.now():%H:%M:%S}] {msg}"
    try: print(line, flush=True)
    except UnicodeEncodeError: print(line.encode("ascii", "replace").decode(), flush=True)
    if LOG: LOG.write(line + "\n"); LOG.flush()


class Fail(Exception):
    pass


def run(cmd, cwd=MAPPER, check=True, quiet=False):
    """Run a command, stream its output into the log, return (rc, tail lines)."""
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
    p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="utf-8", errors="replace", env=env)
    tail = []
    for line in p.stdout:
        line = line.rstrip("\n"); tail.append(line)
        if len(tail) > 400: tail = tail[-400:]
        if not quiet: log("    | " + line[:200])
    rc = p.wait()
    if check and rc != 0:
        raise Fail(f"command failed (exit {rc}): {' '.join(map(str, cmd))[:160]}\n" + "\n".join(tail[-8:]))
    return rc, tail


def git(*args, check=True):
    return run(["git", *args], cwd=REPO, check=check, quiet=True)


def mem_pct():
    class MS(ctypes.Structure):
        _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong), ("tp", ctypes.c_ulonglong), ("ap", ctypes.c_ulonglong),
                    ("tpf", ctypes.c_ulonglong), ("apf", ctypes.c_ulonglong), ("tv", ctypes.c_ulonglong), ("av", ctypes.c_ulonglong), ("x", ctypes.c_ulonglong)]
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return 100.0 * m.ap / m.tp


def keep_awake():
    # ES_CONTINUOUS | ES_SYSTEM_REQUIRED: no idle sleep while this process lives (changes no setting; a closed lid can still sleep it)
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)


def load_state():
    return json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else None


def save_state(st):
    json.dump(st, open(STATE, "w", encoding="utf-8"), indent=1)


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def run_counts(path):
    c = Counter()
    with open(path, encoding="utf-8") as f:
        for l in f:
            l = l.strip()
            if l: c[json.loads(l)["properties"].get("SourceRun")] += 1
    return c


HATCH_RX = re.compile(r"^(const ENABLE_HATCH_FILL\s*=\s*)(true|false);", re.M)


def set_hatch(value):
    s = open(RENDERER, encoding="utf-8", newline="").read()
    new, n = HATCH_RX.subn(r"\g<1>%s;" % ("true" if value else "false"), s)
    if n != 1: raise Fail("could not find the ENABLE_HATCH_FILL line in renderer.js")
    if new != s: open(RENDERER, "w", encoding="utf-8", newline="").write(new)


# ------------------------------------------------------------------ stages
def st_preflight(st, a):
    pct = mem_pct(); log(f"available memory {pct:.0f}%")
    if pct < a.min_mem: raise Fail(f"only {pct:.0f}% memory available (< {a.min_mem}%): close programs (Edge, Excel), then --resume")
    free_gb = shutil.disk_usage("C:\\").free / 2 ** 30; log(f"disk free {free_gb:.0f} GB")
    if free_gb < 5: raise Fail("less than 5 GB disk free")
    od = subprocess.run(["tasklist", "/FI", "IMAGENAME eq OneDrive.exe"], capture_output=True, text=True).stdout
    if "OneDrive.exe" in od: log("WARNING: OneDrive is running -- it can sync the 447 MB master mid-write and eat memory; pause it if you can")
    for p in (CANON, os.path.join(CANON, "polareas"), MASTER, VERSION, RENDERER, os.path.join(DIST, "mapper"), os.path.join(DIST, "quicklook")):
        if not os.path.exists(p): raise Fail(f"missing {p}")
    m = HATCH_RX.search(open(RENDERER, encoding="utf-8").read())
    if not m: raise Fail("renderer.js hatch flag line not found")
    st["hatch_original"] = m.group(2) == "true"
    if git("rev-parse", "--abbrev-ref", "HEAD")[1][-1].strip() != "master": raise Fail("main checkout is not on branch master")
    git("fetch", "-q")
    behind = git("rev-list", "--count", "HEAD..origin/master")[1][-1].strip()
    if behind != "0": raise Fail(f"local master is {behind} commit(s) behind origin -- pull first")
    staged = [s for s in git("diff", "--cached", "--name-only")[1] if s.strip()]
    if staged: raise Fail(f"files already staged in git: {staged[:5]} -- unstage them (git reset) so the commit contains only the data files")
    log("preflight OK")


def st_detect(st, a):
    import incremental_update_master as ium
    since = st["since"]; log(f"canonical changes since {time.ctime(since)}")
    touched, cities, changed = ium.detect_touched_names(since)
    touched -= ium.SKIP_NAMES
    names = sorted(touched) + (["Cities"] if cities else [])
    log("changed files: " + ", ".join(f"{k}={len(v)}" for k, v in changed.items()) + f" -> {len(names)} roots")
    os.makedirs(LOGDIR, exist_ok=True)
    st["names_file"] = os.path.join(LOGDIR, f"names_{st['run_id']}.txt")
    open(st["names_file"], "w", encoding="utf-8").write("\n".join(names) + "\n")
    st["n_names"] = len(names)
    if a.dry_run: log("first 15 roots: " + ", ".join(names[:15]))


def st_version(st, a):
    s = open(VERSION, encoding="utf-8").read()
    today = datetime.date.today().isoformat()
    s2 = re.sub(r'("data"\s*:\s*)"[^"]*"', r'\g<1>"%s"' % today, s)
    s2 = re.sub(r'("contentEnd"\s*:\s*)-?\d+(\.\d+)?', r"\g<1>%s" % a.content_end, s2)
    json.loads(s2)
    if s2 != s: open(VERSION, "w", encoding="utf-8", newline="").write(s2)
    log(f"version.json: data {today}, contentEnd {a.content_end} (app date untouched)")


def st_master(st, a):
    if st["n_names"] == 0: log("no changed roots -- nothing to merge"); return
    bk = st.get("backup") or os.path.join(EXPORTS, "overnight_backup", "master_before.geojsonl")
    if not os.path.exists(bk):
        os.makedirs(os.path.dirname(bk), exist_ok=True); log("backing up master ..."); shutil.copy2(MASTER, bk)
    st["backup"] = bk; save_state(st)
    regen_log = os.path.join(LOGDIR, f"regen_{st['run_id']}.tsv")      # resumable: names logged OK are skipped on --resume
    run([sys.executable, "regenerate_full_master.py", "--names-file", st["names_file"], "--log", regen_log])
    errs = [l for l in open(regen_log, encoding="utf-8") if "\tERROR\t" in l] if os.path.exists(regen_log) else []
    if errs: raise Fail(f"{len(errs)} root(s) errored during export (first: {errs[0][:150]}) -- fix, then --resume (errored roots are retried)")
    old, new = run_counts(bk), run_counts(MASTER)
    lost = [k for k in old if k not in new]
    log(f"master rows {sum(old.values())} -> {sum(new.values())}; runs {len(old)} -> {len(new)}; new runs: {[k for k in new if k not in old]}")
    if lost: raise Fail(f"runs LOST from master: {lost[:10]} (backup at {bk})")
    if sum(new.values()) < 0.99 * sum(old.values()): raise Fail(f"master lost more than 1% of its rows (backup at {bk})")
    for d, k in sorted(((new[k] - old.get(k, 0), k) for k in new if new[k] != old.get(k, 0)), key=lambda x: -abs(x[0]))[:30]: log(f"    {d:+d} {k}")
    st["master_rows"] = sum(new.values())


def st_quicklook(st, a):
    run([sys.executable, os.path.join(TOOLS, "content_tools", "quicklook_build.py")], quiet=True)
    run([sys.executable, os.path.join(TOOLS, "content_tools", "quicklook_refs.py")])
    idx = json.load(open(os.path.join(QL_SRC, "data", "index.json"), encoding="utf-8"))
    log(f"index.json: mapperEnd {idx.get('mapperEnd')}, built {idx.get('built')}")
    if float(idx.get("mapperEnd")) != float(a.content_end): raise Fail(f"Quick View mapperEnd {idx.get('mapperEnd')} != --content-end {a.content_end}")
    if idx.get("built") != datetime.date.today().isoformat(): raise Fail("Quick View index.json 'built' is not today")
    n = len([f for f in os.listdir(os.path.join(QL_SRC, "data")) if f.endswith(".json")]); log(f"{n} data files")
    if n < 20: raise Fail("suspiciously few Quick View data files")


def st_geodata(st, a):
    set_hatch(False)
    for s in ("build_geodata", "merge_geodata", "export_geodata_csv", "build_city_geodata", "merge_city_geodata"):
        log(f"== {s}.py"); run([sys.executable, s + ".py"], quiet=True)
    stat = {}
    for l in git("diff", "--numstat", "--", *DATA_FILES)[1]:
        p = l.split("\t")
        if len(p) == 3: stat[p[2]] = (int(p[0]) if p[0].isdigit() else 0, int(p[1]) if p[1].isdigit() else 0)
    log("diff (added/removed lines): " + ", ".join(f"{k.split('/')[-1]} +{v[0]}/-{v[1]}" for k, v in stat.items()))
    g = stat.get("mapper/geodata.csv", (0, 0))
    if g[0] > a.max_geo_rows or g[1] > a.max_geo_rows: raise Fail(f"geodata.csv changed by more than {a.max_geo_rows} rows -- looks wrong; inspect git diff")
    for l in git("diff", "-U0", "--", "mapper/geodata.csv")[1]:
        if l.startswith(("+", "-")) and not l.startswith(("+++", "---")): log("    " + l[:150])


def st_commit(st, a):
    git("add", *DATA_FILES)
    staged = [s for s in git("diff", "--cached", "--name-only")[1] if s.strip()]
    extra = [s for s in staged if s not in DATA_FILES]
    if extra: raise Fail(f"unexpected staged files: {extra[:5]} -- unstage them (git reset) and --resume")
    if not staged: log("nothing new to commit"); return
    git("commit", "-q", "-m", f"MAPPER data: content through {a.content_end} (geodata, cities, version)\n\n{TRAILER}")
    git("push", "-q")
    local = git("rev-parse", "HEAD")[1][-1].strip(); remote = git("ls-remote", "origin", "master")[1][-1].split()[0]
    if local != remote: raise Fail(f"push not confirmed: local {local[:7]} != remote {remote[:7]}")
    st["commit"] = local[:7]; log(f"committed + pushed {local[:7]} ({len(staged)} files), remote hash matches")


def robocopy(src, dst, *flags):
    r = subprocess.run(["robocopy", src, dst, *flags, "/NP", "/NJH", "/NJS", "/NDL"], capture_output=True, text=True)
    if r.returncode >= 8: raise Fail(f"robocopy failed ({r.returncode}) {src}")


CODE_FILES = ("mapper.html", "version.json", "refs.json", "sahm-logo.png", "map_2000CE.png", "favicon.ico")
DATA_DIRS = ("polareas", "pols", "coasts", "niw", "cities", "inwaters")


def verify_dist():
    T = os.path.join(DIST, "mapper"); bad, n = [], 0
    def cmp(src, dst):
        nonlocal n; n += 1
        if not os.path.exists(dst): bad.append(("MISSING", dst))
        elif os.path.getsize(src) != os.path.getsize(dst) or md5(src) != md5(dst): bad.append(("DIFF", dst))
    for s in DATA_DIRS:
        for r, _, fs in os.walk(os.path.join(CANON, s)):
            for f in fs: p = os.path.join(r, f); cmp(p, os.path.join(T, os.path.relpath(p, CANON)))
    cmp(os.path.join(CANON, "primaries.txt"), os.path.join(T, "primaries.txt"))
    for f in CODE_FILES: cmp(os.path.join(MAPPER, f), os.path.join(T, f))
    for f in os.listdir(os.path.join(MAPPER, "js")):
        p = os.path.join(MAPPER, "js", f)
        if os.path.isfile(p): cmp(p, os.path.join(T, "js", f))
    for f in os.listdir(os.path.join(QL_SRC, "data")): cmp(os.path.join(QL_SRC, "data", f), os.path.join(DIST, "quicklook", "data", f))
    cmp(os.path.join(QL_SRC, "index.html"), os.path.join(DIST, "quicklook", "index.html"))
    return n, bad


def st_dist(st, a):
    T = os.path.join(DIST, "mapper")
    for f in CODE_FILES: shutil.copy2(os.path.join(MAPPER, f), os.path.join(T, f))
    shutil.copytree(os.path.join(MAPPER, "js"), os.path.join(T, "js"), dirs_exist_ok=True)
    robocopy(CANON, T, "primaries.txt", "/XO")
    for s in DATA_DIRS: robocopy(os.path.join(CANON, s), os.path.join(T, s), "/E", "/XO")
    robocopy(os.path.join(QL_SRC, "data"), os.path.join(DIST, "quicklook", "data"), "/MIR")
    shutil.copy2(os.path.join(QL_SRC, "index.html"), os.path.join(DIST, "quicklook", "index.html"))
    log("dist built; verifying every file byte for byte (about 10 minutes) ...")
    n, bad = verify_dist()
    log(f"verified {n} files, mismatches: {len(bad)}")
    if bad: raise Fail(f"{len(bad)} dist mismatch(es), e.g. {bad[:3]}")
    if not re.search(r"ENABLE_HATCH_FILL\s*=\s*false;", open(os.path.join(T, "js", "renderer.js"), encoding="utf-8").read()): raise Fail("dist renderer.js has the hatch flag ON")
    log(f"dist version.json: {json.load(open(os.path.join(T, 'version.json'), encoding='utf-8'))}")


FUNCS = {"preflight": st_preflight, "detect": st_detect, "version": st_version, "master": st_master,
         "quicklook": st_quicklook, "geodata": st_geodata, "commit": st_commit, "dist": st_dist}


def main():
    global LOG
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--content-end", required=True, help="new contentEnd year, written as --content-end=-231")
    ap.add_argument("--resume", action="store_true", help="continue the interrupted run (skips completed stages)")
    ap.add_argument("--dry-run", action="store_true", help="preflight + detect only; changes nothing")
    ap.add_argument("--only", choices=STAGES, help="run one stage only (testing)")
    ap.add_argument("--since", type=float, help="override the 'changed since' epoch time")
    ap.add_argument("--min-mem", type=float, default=10.0, help="abort below this percent of memory available")
    ap.add_argument("--max-geo-rows", type=int, default=150, help="abort if geodata.csv changes by more rows than this")
    a = ap.parse_args()
    os.makedirs(LOGDIR, exist_ok=True)
    st = load_state() if a.resume else None
    if st and st.get("content_end") != a.content_end: raise SystemExit("saved run has a different --content-end; delete exports\\overnight_state.json to start fresh")
    if not st:
        st = {"run_id": datetime.datetime.now().strftime("%Y%m%d_%H%M"), "content_end": a.content_end,
              "since": a.since or os.path.getmtime(MASTER), "completed": []}
    LOG = open(os.path.join(LOGDIR, f"run_{st['run_id']}.log"), "a", encoding="utf-8")
    keep_awake()
    real = not a.dry_run and not a.only
    log(f"overnight_update run {st['run_id']} content-end {a.content_end} {'DRY RUN' if a.dry_run else ''} resume={a.resume}")
    t0 = time.time(); ok = False; failed = None
    try:
        stages = [a.only] if a.only else (["preflight", "detect"] if a.dry_run else STAGES)
        for name in stages:
            if real and name in st["completed"] and name not in ("preflight",): log(f"--- {name}: already done (resume)"); continue
            log(f"--- {name}"); t1 = time.time()
            if name in ("detect", "master", "quicklook", "geodata", "commit", "dist") and "names_file" not in st and name != "detect" and not a.only:
                raise Fail("no names file in saved state")
            FUNCS[name](st, a)
            log(f"--- {name} OK ({time.time() - t1:.0f}s)")
            if real: st["completed"].append(name); save_state(st)
        ok = True
    except Fail as e:
        failed = str(e); log("FAILED: " + failed)
    except Exception:
        failed = traceback.format_exc(); log("CRASH: " + failed)
    finally:
        try:
            if not a.dry_run and st.get("hatch_original") is True: set_hatch(True)     # always leave the local flag as we found it
        except Exception as e: log(f"COULD NOT RESTORE HATCH FLAG: {e}")
    el = (time.time() - t0) / 60
    result = "FAILED" if not ok else ("OK -- ready to deploy" if real else "dry run / single stage OK")
    lines = [f"overnight_update run {st['run_id']}  content-end {a.content_end}  elapsed {el:.0f} min", "RESULT: " + result, ""]
    if failed: lines += ["REASON:", failed, "", f"Fix the cause, then:  python tools\\overnight_update.py --content-end={a.content_end} --resume"]
    lines += [f"completed stages: {', '.join(st['completed']) or 'none'}",
              f"roots processed: {st.get('n_names', '?')}   master rows: {st.get('master_rows', '?')}   commit: {st.get('commit', '-')}",
              f"master backup: {st.get('backup', '-')}   log: {LOG.name}"]
    if ok and real:
        lines += ["", "NEXT (your own terminal -- the Cloudflare login lives there):", '  cd "C:\\my stuff\\claudetest"', "  npx wrangler deploy",
                  "then check https://mapper.historymaps.org/mapper/version.json and /quicklook/data/index.json, and resume OneDrive sync.",
                  "The local hatch flag is already restored (renderer.js shows modified = expected; never commit it)."]
    rep = os.path.join(LOGDIR, f"report_{st['run_id']}.txt"); open(rep, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    log(""); [log(l) for l in lines]; log(f"report: {rep}")
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
