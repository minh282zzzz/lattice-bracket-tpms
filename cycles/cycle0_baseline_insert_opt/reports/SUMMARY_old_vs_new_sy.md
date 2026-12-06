# LatticeOpt bracket — OLD vs NEW lattice yield strengths (2026-11-25)

The same stress-driven zoning optimizer (`run_bracket_opt.py`) ran twice. The only difference between the runs is the lattice yield set `sy`
(`LATTICE_SY=old|new`). The results are in `bracket_opt_sy_old/` and `bracket_opt_sy_new/`.
**Safety factors (SF) are given as numbers for comparison only. SF qualification is deferred:** this summary sets no
minimum SF and gives no pass/fail verdict. The optimizer's own internal stop rule (every core element SF ≥ 1.65) was kept unchanged.

## 1. Model fix this comparison depends on
The STEP body `bearing_bracket` is a `BREP_WITH_VOIDS`. Abaqus imports it as a **filled** 103,656 mm³ solid plus a separate
56,005 mm³ cavity cell; the void is lost. Boolean cut, merge with `keepIntersections` and `AddCells` all left the shell filled
(the meshed volume stayed at 103,847 mm³). The earlier `bracket_opt/` result (max U 0.8947 mm, core vM = 0, "converged" at iter1) is therefore
**invalid**: the core carried no load, so any `sy` change would have had no effect.

Fix (approved by the user): mesh the filled outer solid as one conformal part (C3D10, 1.6 mm, 185,740 tets) and tag each
tet as core if its centroid lies inside the imported core body, otherwise as Ti64 shell. No tie is needed.

| | tagged mesh | Fusion | diff |
|---|---|---|---|
| shell | 109,721 tets, 47,090.5 mm³ | 47,651 mm³ | −1.2 % |
| core | 76,019 tets, 56,756.6 mm³ | 56,000 mm³ (CAD 56,005) | +1.3 % |

Sanity run (`bracket_opt_sanity/sanity.json`). The start session cross-checked it independently: reaction-force sum = [−4000, 0, 4000] N.
- Whole core Gyroid 0.40: core max vM 88.3 MPa, core max |U| 1.38 mm, max |U| 1.405 mm, stiffness 6,538 N/mm.
- Whole core Gyroid 0.25: core max vM 63.8 MPa, max |U| 1.653 mm, stiffness 5,533 N/mm.
The core now carries load, and the lattice choice changes the response.

Limits of the fix: the 2 mm skin is only about 1–2 tets thick and its inner face is stair-stepped, so shell stresses are mesh-sensitive.
Re-exporting the STEP from Fusion as two closed solids would give a resolved skin.

## 2. Yield inputs
![sy inputs](summary_figs/fig1_sy_inputs.png)

| lattice | rho | OLD sy (MPa) | NEW sy (MPa) | Gibson–Ashby 0.30·882.5·ρ^1.5 (reference, not run) | E* used (MPa) |
|---|---|---|---|---|---|
| Gyroid | 0.25 | 33.09 | 57.4 | 33.1 | 8,690.6 |
| Gyroid | 0.40 | 66.98 | 95.1 | 67.0 | 18,103.1 |
| Gyroid | 0.60 | 123.04 | 159.2 | 123.0 | 35,778.1 |
| I-WP | 0.408 | 84.00 | 142.6 | 69.0 | 24,515.6 |

- **OLD:** for the gyroids, the pre-RVE values are exactly the Gibson–Ashby 0.30·ρ^1.5 values (the Antigravity handoff's reference method).
  Gyroid 0.40 = Fusion's 66.98. Where the I-WP value of 84 came from is not recorded.
- **NEW:** RVE first-yield strength from `rve_check/rve_strength_summary.json`: linear-elastic, uniaxial z-compression, interior
  elements ≥ 0.5 mm from the faces, scaled so the solid reaches 882.5 MPa.
- **E\* cross-check:** gyroid 0.41 RVE gives 18,103 MPa against Fusion's 18,202 MPa (−0.54 %). Both runs use the same E\*, so only the strength changes.

## 3. Results (final iteration of each run)
| | OLD sy | NEW sy | NEW vs OLD |
|---|---|---|---|
| converged | yes, iter 3 (4 FE solves) | yes, iter 2 (3 FE solves) | |
| total mass (kg) | 0.3102 | 0.2841 | −8.4 % |
| shell / core mass (kg) | 0.2086 / 0.1015 | 0.2086 / 0.0755 | core −25.6 % |
| ring displacement along F (mm) | 0.709 | 0.850 | +20 % |
| stiffness, abs(F) / u_F (N/mm) | 7,980 | 6,652 | −16.6 % |
| max abs(U) (mm) | 1.083 | 1.328 | +23 % |
| shell max vM, integration point (MPa) | 738.7 | 849.5 | +15 % |
| shell 99.9th-percentile vM (MPa) | 331.7 | 364.1 | +10 % |
| core max vM (MPa, inside Ti64 inserts) | 264.9 | 274.0 | |
| shell SF = 882.5 / shell max (number only) | 1.195 | 1.039 | |
| core min SF (number only) | 1.651 (GYR_040) | 1.753 (GYR_040) | |

Baseline iter0 is the same in both runs (whole core Gyroid 0.40): 0.3092 kg, 6,538 N/mm, shell max 758.4 MPa. Core min SF was 0.758 with OLD sy and 1.077 with NEW sy.

![final metrics](summary_figs/fig4_final_metrics.png)

### Zone assignment
| zone | OLD elems / vol (mm³) | NEW elems / vol (mm³) |
|---|---|---|
| Ti64 solid insert | 12,854 / 7,664 | 3,756 / 1,679 |
| I-WP 0.40 transition | 10,377 / 7,318 | 6,733 / 4,004 |
| Gyroid 0.40 | 16,342 / 12,168 | 7,563 / 6,323 |
| Gyroid 0.25 | 36,446 / 29,607 | 57,967 / 44,751 |

![zone maps](summary_figs/fig2_zone_maps.png)

Both runs put Ti64 and I-WP inserts along the inner face of the vertical arm and around the ring boss.
- **OLD:** lower lattice strengths flag far more of the core as hot, so it adds about 4.6× more Ti64 and a wide band of Gyroid 0.40 along the sloped arm.
- **NEW:** turns almost 79 % of the core volume into Gyroid 0.25.

### Mises contours (same scale 0–300 MPa, grey above 300; deformation ×5)
The legend's top value is the extrapolated nodal peak (OLD 1,481 MPa, NEW 1,704 MPa). It is a local hotspot. The table above uses integration-point values.

| OLD | NEW |
|---|---|
| ![old iso](summary_figs/fig3_mises_old_iso.png) | ![new iso](summary_figs/fig3_mises_new_iso.png) |
| ![old cut](summary_figs/fig3_mises_old_cutY0.png) | ![new cut](summary_figs/fig3_mises_new_cutY0.png) |

Bottom row: section cut at y = 0, showing the core interior.

### Convergence
![convergence](summary_figs/fig5_convergence.png)

## 4. Reading the difference
- Raising `sy` (NEW) means fewer core elements fall below the optimizer's SF threshold. The optimizer therefore adds less Ti64 and I-WP
  and moves more of the core to Gyroid 0.25. That saves 26 g (−8.4 %) but costs 17 % stiffness.
- The shell carries more of the load in NEW: its peak vM goes up from 739 to 850 MPa. The optimizer only checks the core,
  so it never reacts to the shell. The minimum SF in both runs is set by the shell, not the lattice.
- **Which set to trust:** NEW, as the better-grounded *input*. Its strengths come from the same RVE geometries and the same voxel
  models as the E\* values used in this model, so stiffness and strength are consistent. OLD (Gibson–Ashby 0.30·ρ^1.5) is a generic correlation, not
  calibrated to these cells, and it gives a heavier, stiffer design.
- NEW's limits:
  - It is a perfect-geometry, single-direction first-yield value with no LPBF defect or surface knockdown.
  - I-WP is not isotropic.
  - So NEW is the upper of the two, and OLD effectively acts as a knockdown of about 0.58–0.77.
- Until as-built coupon data exist, report both. Use NEW for the mass/stiffness trade-off, and OLD as the conservative bound.

## 5. Caveats
- Mesh-split model: thin, stair-stepped skin; shell peaks sit at bolt holes and inner-arm edges and are mesh-dependent.
  No mesh-convergence study was done. The 1.6 mm seed was put back (the IDE edit had raised it to 2.0 mm).
- Linear static analysis, homogenised isotropic lattices, element-wise zoning. No manufacturability filter beyond the 2.5 mm halo and 4 mm I-WP band.
- In the zone map, each element is shown at its centroid for the slice |y| < 3 mm only. It is not a CAD-ready zone geometry.

## 6. Files
- Runs: `bracket_opt_sy_old/`, `bracket_opt_sy_new/`. Each holds `opt_history.json`, `final_zone_summary.json`, `iter*_zones.json` and the ODBs.
- Sanity check: `bracket_opt_sanity/`. Figure scripts: `make_summary_figs.py` (run with `abaqus python`) and `summary_contours_abq.py` (`abaqus cae noGUI=`).
- Model changes are in `run_bracket_opt.py`; the backup from before the mesh split is `../LatticeOpt_20261125_backup_0040/run_bracket_opt_before_meshsplit.py`.
- Antigravity (agy) work: only subtask 1, `rve_check/rve_strength.py`, which Claude reviewed and ran. After the user's decision, nothing else went to agy.
