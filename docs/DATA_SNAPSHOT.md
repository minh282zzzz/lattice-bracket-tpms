# DATA SNAPSHOT (generated, do not edit by hand)

Generated 2026-12-09 by `docs/export_snapshot.py` from `docs/data_status.json`. Final cycle: **C10**.
Paths are relative to PROJECT_ROOT (or the repo for `results/`).

## VERIFIED_FINAL

| run | value(s) | extraction / note | source | file date |
|---|---|---|---|---|
| c10_global | mass_kg = 0.2836<br>k_N_per_mm = 7,221.8<br>skin_max_MPa = 500.9<br>skin_SF_raw = 1.7619<br>lattice_max_MPa = 506.2<br>lattice_SF_raw = 1.7436<br>skin_energy_pct = 77.339<br>tie_unmatched = 10 | Gauss point (IP) max, no nodal averaging; domain per part (SKIN-1 / LATTICE-1, whole part) | `cycles/cycle10_plan/global/c10_graded_L12_b27_verify.json` | 2026-12-06 |
| c10_drain | mass_kg = 0.2835<br>k_N_per_mm = 7,221.8<br>skin_max_MPa = 500.9 | as c10_global, with two 3 mm drain holes | `cycles/cycle10_plan/stepD/c10d_drain_verify.json` | 2026-12-06 |
| c10_junction_box2_h005 | h_mm = 0.05<br>raw_max_MPa = 525.9<br>SF_raw = 1.678<br>p999_MPa = 500.1<br>dof = 1,444,305 | smooth body-fitted submodel, fillet 1.0 mm, box +-2.2 mm; element value = max over IPs; lattice elements >= 1.5 mm inside cut faces (INTERIOR) | `cycles/cycle10_plan/stepA/c10s_h005_box2_r10_sub.json` | 2026-12-06 |
| c10_junction_box2_h007 | h_mm = 0.07<br>raw_max_MPa = 514.3<br>SF_raw = 1.716 | as box2_h005 | `cycles/cycle10_plan/stepA/c10s_h007_box2_r10_sub.json` | 2026-12-06 |
| c10_junction_box2_h010 | h_mm = 0.1<br>raw_max_MPa = 483.9<br>SF_raw = 1.8239 | as box2_h005 | `cycles/cycle10_plan/stepA/c10s_h010_box2_r10_sub.json` | 2026-12-06 |
| c10_junction_box4_h010 | h_mm = 0.1<br>raw_max_MPa = 527.6<br>SF_raw = 1.6727 | as box2_h005 but box +-4 mm | `cycles/cycle10_plan/stepA/c10s_h010_box4_r10_sub.json` | 2026-12-06 |
| c10_junction_gci | see note | Roache/Celik (2008) 3-grid GCI over box +-2.2 h=0.10/0.07/0.05 mm: p = 2.588, sigma_ext = 534.33 MPa (SF_ext = 1.652), GCI_fine_21 = 1.99 % (Fs = 1.25), asymptotic ratio = 1.023 | `cycles/cycle10_plan/stepA/c10s_h005_box2_r10_sub.json` | 2026-12-06 |
| c10_unitcell_sweep | see note | voxel-measured wall (h 0.0625 mm, L 10 mm): median and p5 per rho. These are NOT the analytic k_w*rho*L value. | `cycles/cycle10_plan/unitcell_sweep.json` | 2026-12-06 |
| c10_overhang | plusY_overhang_pct = 7.96 |  | `cycles/cycle10_plan/stepD/overhang.json` | 2026-12-06 |
| c10_buckling | see note | reversed load, lambda1 = 15.939 read from .dat eigenvalue table (not JSON) | `cycles/cycle10_plan/stepE/c10_buckle_rev.dat` | 2026-12-06 |
| c10_fatigue_screen | see note | Goodman screen at 1e7 cycles, skin max IP 500.9 MPa: n = 0.512 (as-built 150 MPa) / 0.651 (ground 200 MPa). Screen only, not a fatigue life analysis. | `cycles/cycle10_plan/stepC/fatigue_c10.md` | 2026-12-06 |
| rve_periodic | see note | PBC RVE at rho ~0.40: Diamond E 22,184 / G 7,972 MPa. Boundary = PBC. | `results/rve_periodic.json` | 2026-11-26 |

## DO NOT CITE (status not VERIFIED_FINAL)

| run | status | why |
|---|---|---|
| c10_voxel_sub_h015_box7 | LEGACY_HISTORY | voxel (staircase) submodel; peak grows with refinement (501->633->718 MPa), replaced by smooth submodel. Do not cite as strength result. |
| rve_free_face_shear | LEGACY_HISTORY | free-face (non-periodic) RVE: Diamond G* 3,061 MPa at rho 0.403. Underestimates shear vs PBC by ~2.6x; cite only with 'free-face BC' label, never next to PBC G13 without that label. |
| tier1_splitp_r50 | OOM | entry job=final_splitp_r50 has status OOM_AT_13GB_LIMIT; no solved result exists. Never cite tie-node counts or stresses for it. |
| tier1_splitp_r20 | INVALID | checked against raw tier1_summary.json: analytic Split-P wall at rho=0.20, L=10 is 0.384 mm < h=0.45 mm; Method 1 filter stripped 10.3 % of lattice voxels (110,692 vs 123,442 for diamond_r20), leaving artificial fragmentation (m=0.25571 kg, k=5,255 N/mm, SF_raw=0.5519). Excluded from regressions. |
| final_printability_edt | INVALID | checked against raw final_printability.json: on h=0.45 mm binary grid, 3D EDT ridge minimum is 2h = 0.90 mm, making wall_frac_below_0_635 = 0.0 a Nyquist resolution artefact. Superseded by unitcell_sweep.json (h=0.0625 mm). |
