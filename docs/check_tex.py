"""Consistency check of a report .tex against DATA_SNAPSHOT.md and forbidden-context rules.

Usage: python docs/check_tex.py report.tex [more.tex ...]
Prints RULE hits (line numbers) and final numbers that never appear. Exit 1 if any rule hits.
Numbers are compared after normalising: thousands separators removed, rounded to the
decimals written in the .tex (so 0.283619 matches 0.2836 and 7,222).
"""
import re, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))

# (name, regex on one line or a 2-line window, message)
RULES = [
    ("splitp_incomplete", r"Split-?P.*sin\s*2X(?!.*0\.2)", "Split-P equation missing the -0.2(...) and -0.4(...) terms"),
    ("splitp_r50_ties", r"82,?838", "82,838 belongs to an OOM run (final_splitp_r50); no solved result"),
    ("eta_d66", r"eta_\{?D66", "eta_D66 mentioned: needs a Ch4 number or remove"),
    ("cite_17_1", r"\[17,\s*1\]", "citation [17, 1] flagged in review"),
    ("wall_044_with_24", r"0\.44\d?\b[^\n]{0,80}24\s*\\?%|24\s*\\?%[^\n]{0,80}0\.44\d?\b", "0.44 next to 24 %: p5 at rho 0.24 is 0.438, median 0.562; say which"),
    ("p999_18pct", r"18\s*\\?%[^\n]{0,60}99\.9|99\.9[^\n]{0,60}18\s*\\?%", "18 % next to p99.9: check the statistic"),
    ("zero_below_0635", r"(?i)^(?!.*(?:superseded|thay thế|withdrawn)).*0\.0\s*\\?%[^\n]{0,80}0\.635", "0.0 % walls < 0.635: check against unitcell p5"),
    ("freeface_vs_pbc", r"3,?061(?![^\n]*free)", "free-face G* 3,061 MPa without the 'free-face' label"),
    ("converged_word", r"^(?!.*GCI).*(?:converg\w*[^\n]{0,80}52[56]\.\d|52[56]\.\d[^\n]{0,80}converg\w*)", "junction peak still rises 2.3 % on last step: avoid 'converged' unless GCI"),
    ("nodal_avg", r"866\.9|Avg:\s*75", "nodal-averaged ODB legend value quoted"),
]

# final numbers that must appear somewhere (value, decimals to try)
FINALS = {"mass 0.2836 kg": 0.283619, "stiffness 7,222 N/mm": 7221.82, "skin max 500.9 MPa": 500.884,
          "junction 525.9 MPa": 525.94, "SF 1.68": 1.678, "skin SF 1.76": 1.7619, "lambda1 15.94": 15.939,
          "p5 wall 0.675 mm": 0.675, "allowable 588.4 MPa": 588.352}

def numbers(text):
    return {float(m.replace(",", "")) for m in re.findall(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+|\d+", text)}

def present(val, nums):
    return any(abs(round(val, d) - n) < 10 ** -(d + 3) for d in range(0, 5) for n in nums)

sys.stdout.reconfigure(encoding="utf-8")
bad = 0
for path in sys.argv[1:]:
    lines = open(path, encoding="utf-8").read().split("\n")
    print(f"== {os.path.basename(path)}")
    for i, ln in enumerate(lines, 1):
        if ln.lstrip().startswith("%"):
            continue
        win2 = ln + " " + (lines[i] if i < len(lines) and not lines[i].lstrip().startswith("%") else "")
        for name, rx, msg in RULES:
            if name == "splitp_incomplete" and not re.search(r"Split-?P", ln):
                continue
            target = win2 if name == "splitp_incomplete" else ln
            if re.search(rx, target):
                bad += 1
                print(f"  RULE {name} line {i}: {msg}\n      {ln.strip()[:160]}")
    nums = numbers("\n".join(lines))
    for label, v in FINALS.items():
        if not present(v, nums):
            print(f"  MISSING final number: {label}")
sys.exit(1 if bad else 0)
