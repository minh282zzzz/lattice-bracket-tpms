# Handoff — Cycle 6b (current best design): +1.5 mm arm skin + periodic-BC anisotropic multi-TPMS core

Written 2026-11-26. All numbers were checked against `results/bracket_opt_cycle6b_pbc_skin15_new/opt_history.json` and the reports in this folder.
**Provenance:** cycle 6b was run overnight (2026-11-25 22:50–23:02) by another session, not by the session that wrote this handoff. Its optimizer script was **not** left in the project root (see §6).

## 1. Status
- **Best design so far, and the first to meet SF ≥ 1.5 everywhere except one known bad mesh element.**
- The design is **not yet frozen** and **not yet exported to CAD**. The user has been asked whether to take 6b as final.

## 2. Model
| Item | Value |
|---|---|
| Part | GrabCAD airplane bearing bracket, Ti-6Al-4V LPBF (E 113,763 MPa, ν 0.35, σy 882.528 MPa, ρ 4,430 kg/m³) |
| Geometry | `bracket_shell_and_core.step` (Fusion). One filled outer solid is meshed and each tet is tagged skin or core by centroid (BREP_WITH_VOIDS work-around) |
| Mesh | C3D10, seed 1.6 mm. 185,740 tets: 109,721 skin (SHELL_E) + 76,019 core (CORE_E) |
| Load | Fx +4,000 N, Fz −4,000 N on the R 8 ring bore (distributing coupling) |
| **Supports** | **Both faces of all 4 bolt holes fixed:** R 2.60 short hole (z 14–17) + R 4.75 bore above (z > 17); the z = 17 shoulder is not fixed |
| Skin | 2 mm solid Ti64, **plus local thickening**: core elements within **1.5 mm** of the skin, inside the box x 100–121, z 22–75 (arm root and bend, all y), become solid Ti64. That is 8,193 elements, 3,730 mm³ |
| Core | Lattice only, homogenised. **Cubic-anisotropic elasticity** (`*Elastic, type=ENGINEERING CONSTANTS`, global axes `CoreGlobalAxes`) with E, ν, G from periodic-BC RVEs |
| Lattice strength | RVE first-yield σy (rve_sweep): GYR 0.25/0.40/0.60/0.80 = 57.4/95.1/159.2/277.2; DIA 0.25/0.40/0.60 = 75.3/128.1/208.6; SWP 0.25/0.40 = 54.9/95.0; IWP 0.25/0.40/0.60 = 65.3/119.4/208.6 MPa |
| Optimizer | Merit-based lattice selection, cycle-3 rule. Stress ∝ E^α with α = 0.69 (> 80 MPa) / 0.45. Target SF 1.65, 2.5 mm halo. Warm start from the cycle-4 layout |

## 3. Periodic-BC lattice stiffness (rve_pbc, ρ ≈ 0.40, 2×2×2 cells, L = 4 mm)
| Lattice | E_z (MPa) | ν | G13 (MPa) | Zener A |
|---|---:|---:|---:|---:|
| Gyroid | 18,833 | 0.316 | 8,322 | 1.16 |
| Diamond | 22,184 | 0.286 | 7,972 | 0.92 |
| I-WP | 23,718 | 0.245 | 7,084 | 0.74 |
| Schwarz P (vpc 32, ρ 0.402) | 17,247 | 0.344 | 10,299 | 1.61 |

G is divided by side³ = 512 mm³ (work-conjugate reaction). See `figures/pbc_elasticity_summary.png`.

## 4. Results (final iter5; converged, no changes after iter5)
| Metric | Value |
|---|---|
| **Total mass** | **0.2864 kg** (−37.6 % vs solid 0.459 kg; +4.3 g vs cycle 4) |
| Core mass | 0.0778 kg |
| **Stiffness** | **7,946 N/mm** |
| Max displacement | 1.332 mm |
| **Core min SF** | **1.670** (raw = filtered), at SWP_040 (107.0, −3.0, 69.0) in the upper bend; **0 core elements < 1.65** |
| Skin SF | raw 1.277 (single distorted tet 71175 at (60.6, −19.0, 58.0), present in every run); **filtered 2.101** (420.1 MPa at the ring–arm fillet (103.6, ±5.0, 26.0)); **p99.9 2.499** |
| Thickened Ti64 layer | max 274.7 MPa (SF 3.21) at (115.2, 2.7, 58.1) |

Iteration history (mass kg / stiffness N/mm / core min SF / elements < 1.65):
iter0 0.2866 / 7,963 / 1.670 / 0 → iter1–5 0.2864 / 7,946 / 1.670 / 0 (it only pruned surplus core mass).

**Zone breakdown (final):**

| Zone | Elements | Volume (mm³) | Share of core |
|---|---:|---:|---:|
| I-WP 0.25 (bulk filler) | 56,707 | 43,321 | 76.3 % |
| Diamond 0.25 | 6,054 | 5,347 | 9.4 % |
| Ti64 (thickened skin) | 8,193 | 3,730 | 6.6 % |
| Schwarz P 0.40 (bend) | 1,760 | 1,798 | 3.2 % |
| I-WP 0.40 | 1,568 | 1,305 | 2.3 % |
| Diamond 0.40 | 1,090 | 829 | 1.5 % |
| Gyroid 0.25 | 366 | 263 | 0.5 % |
| Others (DIA/IWP 0.60, GYR 0.80, …) | 281 | 164 | 0.3 % |

## 5. Context: where 6b stands
| Design | Mass (kg) | Min SF (convention) |
|---|---:|---|
| Tok & Fedai 2025 (origin paper), Ti64 TO | 0.201 | 1.32 raw (below its own 1.5 target) |
| Fusion M6 solid TO | 0.244 | 1.516 (supports: R 4.75 bores only) |
| **Cycle 6b** | **0.2864** | core 1.670, skin 2.10 filtered (raw 1.28 = bad tet) |
| Cycle 4 (+1.0 mm, isotropic) | 0.2821 | core 1.40; becomes 1.42 with anisotropy, 10 elements < 1.65 |
| Cycles 6 / 7 (this session: +1.0 mm, anisotropic, re-optimized) | 0.281 | 1.10 / 1.38. Re-optimizing at +1.0 mm degrades; the skin thickness is what fixes it |

Explicit check (cycle 5, voxel submodel of cycle 4): bulk wall stress is safe (lattice P99.9 SF 2.54). Peaks of 765–832 MPa are at voxel stair-step corners at the skin–lattice junction (6–15 elements). **Not yet repeated for 6b.**

## 6. How to re-run 6b (about 12 min, about 10 GB scratch on D:)
- The other session's script is **missing** from the root. `results/.../Bracket_Cycle6_Opt.jnl` holds the CAE journal.
- To rebuild: start from `run_bracket_opt_cycle6.py` (this session; PBC G/E, cubic constants, merit rule), with `SKIN_GROW_MM=1.5`. **Change the warm start:**
  - It reads the cycle-4 zones, which carry the 1.0 mm Ti64 set, and asserts that the Ti64 set equals SKIN_ADD. That assert will fail at 1.5 mm.
  - Instead, warm-start from `iter5_graded_opt_zones.json` here, or map the cycle-4 lattice and then set SKIN_ADD to Ti64.
- Run: `python ~/.claude/skills/sim-pipeline/scripts/simpipe.py run c6b <root> 25 d "set SKIN_GROW_MM=1.5&& set LATTICE_SY=new&& abaqus cae noGUI=<script>.py"`.
- Measured timing: about 1 min mesh and tag, then about 1 min 45 s per solve × 6.

## 7. Open items before print
1. **Freeze 6b** (user decision pending).
2. **Skin/core as separate parts** (Fusion re-export, two closed solids). This gives a skin ≥ 3 elements thick and removes the bad tet 71175, so the raw whole-part SF becomes meaningful (target ≥ 1.5).
3. **Explicit voxel submodel of 6b** (`voxel_submodel.py` with `SUB_GLOBAL=` the 6b run). Ideally use the blended field to check the junction peaks.
4. **CAD/STL:** `blend_lattice_field.py --run <6b> --export-voxels ...`, then marching cubes, then join to the skin. Add **powder-escape holes** (closed skin) and check minimum wall/feature sizes for LPBF (paper: ≥ 1.143 / 0.635 mm).
5. Optional: run M6 with the same all-hole supports, for a like-for-like comparison with 6b.

## 8. Files in this folder
- `results/bracket_opt_cycle6b_pbc_skin15_new/`: ODBs (iter0–5), `*_zones.json`, `opt_history.json`, `final_zone_summary.json`, CAE/JNL
- `reports/`: `CYCLE5_CYCLE6_COMPARISON_REPORT.md` (full write-up), `SF_REPORT.md`, `COMPARE_CYCLES.md`
- `figures/`: contours (Mises / Tresca / S13; whole part and core; iso, cut y = 0, cut x = 110), `lattice_halfcut_y0_cycle6b_blended.png`, `cycle6b_skin_preview.png`, `pbc_elasticity_summary.png`, `cycle5_submodel_stress_dist.png`, `full_project_comparison.png`
