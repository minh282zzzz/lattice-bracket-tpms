"""Write docs/DATA_SNAPSHOT.md from raw result JSON + docs/data_status.json.

Usage:  set PROJECT_ROOT=<folder with cycles/...>   then   python docs/export_snapshot.py
Raw JSON is only read, never written. Runs whose status is not VERIFIED_FINAL are listed
in a separate "do not cite" table and their numbers are not printed.
"""
import json, os, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
ROOT = os.environ.get("PROJECT_ROOT")
if not ROOT:
    sys.exit("set PROJECT_ROOT to the project data folder")

def dig(d, dotted):
    # keys may contain '-' or '+', so split only on '.' between known parts
    for k in dotted.split("."):
        d = d[k]
    return d

def fmt(v):
    if isinstance(v, float):
        return f"{v:,.4f}".rstrip("0").rstrip(".") if abs(v) < 100 else f"{v:,.1f}"
    return f"{v:,}" if isinstance(v, int) else str(v)

status = json.load(open(os.path.join(HERE, "data_status.json"), encoding="utf-8"))
ok, bad, missing = [], [], []
for r in status["runs"]:
    base = REPO if r.get("root") == "repo" else ROOT
    p = os.path.join(base, r["path"])
    if r["status"] != "VERIFIED_FINAL":
        bad.append(r); continue
    if not os.path.exists(p):
        missing.append(r); continue
    vals = {}
    if r.get("fields"):
        d = json.load(open(p, encoding="utf-8"))
        for name, key in r["fields"].items():
            try:
                vals[name] = fmt(dig(d, key))
            except (KeyError, TypeError):
                vals[name] = "KEY_MISSING"
    ok.append((r, vals, datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d")))

out = ["# DATA SNAPSHOT (generated, do not edit by hand)", "",
       f"Generated {datetime.date.today()} by `docs/export_snapshot.py` from `docs/data_status.json`. Final cycle: **{status['final_cycle']}**.",
       "Paths are relative to PROJECT_ROOT (or the repo for `results/`).", "",
       "## VERIFIED_FINAL", "", "| run | value(s) | extraction / note | source | file date |", "|---|---|---|---|---|"]
for r, vals, date in ok:
    v = "<br>".join(f"{k} = {x}" for k, x in vals.items()) or "see note"
    out.append(f"| {r['id']} | {v} | {r.get('extraction', r.get('note', ''))} | `{r['path']}` | {date} |")
out += ["", "## DO NOT CITE (status not VERIFIED_FINAL)", "", "| run | status | why |", "|---|---|---|"]
out += [f"| {r['id']} | {r['status']} | {r.get('note', '')} |" for r in bad]
if missing:
    out += ["", "## MISSING SOURCE FILES", ""] + [f"- {r['id']}: `{r['path']}`" for r in missing]
open(os.path.join(HERE, "DATA_SNAPSHOT.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print(f"{len(ok)} verified, {len(bad)} excluded, {len(missing)} missing")
assert not any("KEY_MISSING" in v for _, vals, _ in ok for v in vals.values()), "a field key is wrong in data_status.json"
