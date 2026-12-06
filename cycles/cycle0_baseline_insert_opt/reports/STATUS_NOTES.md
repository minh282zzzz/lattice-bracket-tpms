# LatticeOpt_20261125 — status (2026-11-25)

## What it does
`run_bracket_opt.py` (Abaqus CAE noGUI) — Ti-6Al-4V LPBF bracket = 2 mm solid shell + infill core (tied).
Fixed at 4 short bolt holes, load Fx=+4000 / Fz=-4000 N on R8 ring bore.
- iter0: whole core = homogenised Gyroid rho 0.40 (baseline, should match Fusion Study 3).
- iter1-4: core elements with SF < 1.65 -> solid Ti64 (+2.5 mm halo), 4 mm I-WP 0.40 transition band,
  low-stress elements -> Gyroid 0.25. Writes `opt_history.json`, `final_zone_summary.json`, `Bracket_Insert3_Opt.cae`.
- Material E values come from `rve_check/` (homogenised TPMS RVE compression, 7 cells).

## What finished
- RVE check: all 7 RVE jobs completed (gyroid 0.25/0.41/0.60/0.80, diamond/I-WP/Schwarz-P 0.40).
  Summary in `rve_check/rve_benchmark_summary.json`. I-WP 0.40 is the stiffest per mass at rho 0.40.

## What failed
Bracket optimisation never got past iter0. Three attempts (abaqus.rpy.1/.2/.rpy):
1. `mdb.openStep` AttributeError (fixed later, probably run from wrong CAE context).
2. KeyError in centroid loop (fixed: now uses node index list).
3. iter0 job: input pre-processor error — **set BOLTS empty, surface RING empty**, so no BC and no load.

Root cause of #3 (likely): wrong bodies. Imported volumes were SHELL=56005, CORE=159662 mm3,
but Fusion values are SHELL=47651, CORE=56000. The body picked as "shell" (56005) is really the core,
so bolt-hole / ring faces are searched on the wrong part and nothing is found. The original
`fusion_match/bracket_fusion_match_abaqus.py` had volume + face-count asserts that would have caught
this; the opt script dropped them. The 159662 body is unexplained (maybe the shell exported as a filled
solid, or a different STEP export) -> needs a look at the STEP bodies.

## Other issues spotted (not blocking)
- Lattice yield strengths (sy 123/84/67/33 MPa) are not from the RVE runs (RVE only gives stiffness);
  only GYR_040's 66.98 traces to Fusion. Strength-based SF in the core rests on these numbers.
- `sf_025` demotion check mixes a stiffness ratio into a stress estimate; `sf_raw` alone is the conservative one.
- No mesh convergence at SEED 1.6 vs Fusion-match 1.0 mm (TARGET_SF 1.65 is the stated margin).
- `rve_gyroid_041` has no stats json; summarize_rve.js hard-codes its values.

## Left to do
1. Fix body identification / load+BC selection so iter0 runs; check iter0 vs Fusion Study 3.
2. Run iter1-4 to convergence, get mass vs SF history.
3. Optional: back lattice yield strengths with RVE stress data; mesh-convergence check of final design.

## 2026-11-25 — goal chosen: calibrate lattice strengths (done)
Method: `rve_check/rve_strength.py` (run: `abaqus python rve_strength.py` in rve_check/, ~30 s).
Macro stress = |sum RF3 on Z1| / 64 mm2; element-averaged vM of solid Ti64, interior elements only
(centroid >= 0.5 mm from all faces); first-yield strength = sigma_macro * 882.528 / vM_max (linear scaling).
Output: `rve_check/rve_strength_summary.json` (also p99.9/p99/p95 variants and C2 = (sy*/sy_s)/rho^1.5).

| RVE | rho | sy* first yield (MPa) | old value in MATS |
|---|---|---|---|
| gyroid_025 | 0.257 | 57.4 | 33.09 |
| gyroid_041 | 0.406 | 95.1 | 66.98 (Fusion) |
| gyroid_060 | 0.598 | 159.2 | 123.04 |
| gyroid_080 | 0.796 | 277.2 | - |
| iwp_040 | 0.408 | 142.6 | 84.00 |
| diamond_040 | 0.390 | 122.2 | - |
| schwarzp_040 | 0.380 | 98.2 | - |

Checks: sigma_macro matches the stiffness summary (e.g. gyroid_060 11449 N / 64 = 178.9 MPa);
vM_max / vM_p99.9 = 1.00-1.15 (no single-element singularity); margin 1.5 mm instead of 0.5 raises sy* by 1-18%,
so 0.5 mm is the conservative pick. `run_bracket_opt.py` MATS sy updated to these values (old ones in a comment).

Caveats: linear-elastic first yield, uniaxial z-compression only (I-WP/diamond are cubic, not isotropic; no shear test);
voxel (stair-step) mesh, vpc 20 (gyroid_041 is finer, 71k elems); no knockdown for LPBF as-built defects/roughness.
Old values were 30-70 % lower, so the optimizer will now promote fewer elements to solid -> check SF with a knockdown if needed.

### Subtask log (Antigravity `agy`)
1. agy -p: write rve_check/rve_strength.py (spec: odbAccess, Z1 RF3, interior filter, percentiles). Conversation d80c674f.
   First try: agy wanted a shell command, auto-denied in headless mode, no file written.
2. agy -c -p: same task, file tools only -> wrote 116-line script. Reviewed by Claude (logic OK, ODB connectivity = node labels),
   run by Claude under Abaqus 2022 Python: 7/7 ODBs processed, no warnings. Sensitivity rerun (margin 1.5 mm) and MATS edit done by Claude.
Backup of pre-change scripts/JSON: ../LatticeOpt_20261125_backup_0040/
