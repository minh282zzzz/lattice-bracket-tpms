# LatticeOpt bracket: summary and comparison of all cycles (updated 2026-12-05)

**Note:** Sections 1–5 preserve the original Stage 1 (C1–C7, 2026-11-26) summary; Sections 6–10 add the explicit real-geometry campaigns (Cycle 8, Graded Diamond + P0–P4 Verification, and `cycle_final_20261202` Tier-1/Tier-2/Printability) using canonical post-audit facts. In all Stage 2 sections, static acceptance requires raw max von Mises $\mathrm{SF} \ge 1.50$ ($\le 588\text{ MPa}$), while `SF_p99.9` and spike-filtered values are own comparative conventions of this study.

**Common setup.** Ti-6Al-4V LPBF bracket. Load: Fx +4000 N, Fz −4000 N on the R8 ring bore. 2 mm solid skin with a homogenised lattice core. Mesh: C3D10 at a 1.6 mm seed, 185,740 tets (109,721 skin / 76,019 core). SF = σy / σvM, target 1.5; the optimizer aims for 1.65.

**Supports.** C1 fixes only the R2.60 short holes. From the Ref run on, both faces of all 4 bolt holes are fixed (R2.60 + R4.75).

## 1. Results table

| Cycle | What changed | Mass (kg) | Stiffness (N/mm) | Core min SF | Core elements < 1.65 | Verdict |
|---|---|---:|---:|---:|---:|---|
| C1 | Gyroid density ladder, isotropic, short-hole BC | 0.2797 | 6,280 | 1.317 | 38 | Below target |
| Ref | C1 design, all-hole BC | 0.2796 | 7,211 | 1.317 | 38 | BC alone adds +15 % stiffness, no SF change |
| C2 | 4 domains: D1 GYR 0.25, D2 DIA 0.40, D3 SWP 0.40, D4 IWP 0.40 | 0.2788 | 7,239 | 1.327 | 38 | Small gain |
| C3 | Merit lattice selection (σy/E^α) over 12 RVE materials | 0.2760 | 7,171 | 1.267 | 37 | Lightest; IWP 0.25 bulk; SF worse |
| C4 | +1.0 mm local skin at arm (5,079 elements, 9.8 g) | 0.2821 | 7,687 | 1.401 | 2 | Big step; hot spot DIA 0.60 at (115, 0.2, 57) |
| C5 | Explicit voxel submodel of C4 (h 0.15 mm) | — | — | 1.06 raw / 1.15 interior (walls) | — | Bulk walls safe (P99.9 SF 2.42–2.54); peaks at voxel stair-step corners |
| C6 | C4 + anisotropic G (KUBC/PBC G/E), re-optimized | 0.2806 | 7,392 | 1.102 | 165 | Worse: SWP in bend attracts shear |
| C6a | +1.0 mm, PBC cubic anisotropy (other session) | 0.2808 | 7,428 | 1.197 | 230 | Worse |
| **C6b** | **+1.5 mm skin, PBC cubic anisotropy** | **0.2864** | **7,946** | **1.670** | **0** | **Best: meets target** |
| C7 | Shear-aware merit (max of E and G ratio), +1.0 mm | 0.2809 | 7,450 | 1.383 | 53 | Recovers part of C6's loss, below target |

## 2. Skin SF (all runs)
- **Raw skin SF:** about 1.28 in every run, set by one distorted tet, 71175 at (60.6, −19.0, 58.0). This is a mesh artifact, not the design.
- **C6b skin SF:** filtered 2.101 (420 MPa at the ring–arm fillet), p99.9 2.499.
- **C6b thickened Ti layer:** peak 274.7 MPa (SF 3.21).
- **C5 skin SF:** P99.9 1.90 (voxel model).

## 3. Trends
1. **Supports.** Fixing all holes raised stiffness by 15 % but left the core hot spot unchanged.
2. **Lattice type and density alone cannot fix the hot spot (C1–C3).** The core is strain-controlled: stress ∝ E^α, so SF ∝ σy/E^α. A denser lattice also attracts more stress.
3. **Local skin thickening is the lever that works.**
   - C3 → C4: elements below 1.65 drop from 37 to 2, for +6 g.
   - C4 → C6b: going from +1.0 to +1.5 mm brings that to 0, for +4.3 g more.
4. **Anisotropy matters.** With cubic G included, the isotropic C4 result is optimistic: 1.40 → 1.42 at iter0, but re-optimizing at +1.0 mm drops SF to 1.10–1.38 (C6/C6a/C7). The shear-aware rule (C7) limits the damage. Only a thicker skin fixes it.
5. **Explicit check (C5).** The homogenised model is right for the bulk. Local peaks at the junction between skin and lattice need the blended field and a smooth (non-voxel) geometry before final sign-off.

## 4. External context
| Design | Mass (kg) | Min SF |
|---|---:|---|
| Origin paper (Tok & Fedai 2025), Ti64 TO | 0.201 | 1.32 raw |
| Fusion M6 solid TO | 0.244 | 1.516 (R4.75 supports only) |
| Solid bracket | 0.459 | — |
| **C6b** | **0.2864** (−37.6 % vs solid) | core 1.67, skin 2.10 filtered |

C6b is about 42 g heavier than M6, but it is the only lattice design that meets SF ≥ 1.5 in the core under all-hole supports.

## 5. Open items
- Freeze C6b.
- Remesh skin and core as separate parts (removes tet 71175).
- Run the voxel submodel of C6b with blending.
- STL export with powder-escape holes.
- Run M6 under the same BC.

Details: `cycle6b_pbc_skin15/HANDOFF_CYCLE6B.md`. Per-cycle figures: `overview/`. Folder map: `INDEX.md`.

---

## 6. Cycle 8: Explicit Real-Geometry Voxel Baselines (`cycle8_real_lattice`, 2026-11-30)
**Setup.** Separate mirror-symmetric C3D10 skin (`188,286` elements; Abaqus `DISTORTION_CHECK.json` flags `48` distorted skin tets, `8` with quality `< 0.01`) tied to explicit C3D8 voxel cores (`L = 8.0 mm`, uniform `rho = 0.25`, `h = 0.35 mm` test and `0.45 mm` coarse, `0` distorted lattice elements). Results from `cycle8_real_lattice/*_test/c8_*_results.json` and `DISTORTION_CHECK.json`:

| Model (`h = 0.35 mm`) | DOF | Lattice elems | Mass (kg) | Stiffness (N/mm) | Skin `SF_raw` / `SF_p99.9` | Lattice `max_vm` (MPa) | Lattice `SF_raw` / `SF_p99.9` | Lattice `< 1.5` |
|---|---:|---:|---:|---:|---|---:|---|---:|
| `diamond_test` | 3,013,323 | 330,806 | 0.2736 | 6,974.8 | 1.7401 / 2.0110 | 697.40 | 1.2655 / 1.7200 | 60 |
| `gyroid_test` | 2,812,452 | 328,923 | 0.2733 | 6,892.5 | 1.7741 / 2.0097 | 756.69 | 1.1663 / 1.7248 | 81 |
| `iwp_test` | 2,829,714 | 325,740 | 0.2727 | 6,868.1 | 1.7422 / 1.9721 | 914.80 | 0.9647 / 1.6261 | 159 |
| `schwarzp_test` | 2,616,561 | 327,818 | 0.2731 | 6,798.1 | 1.7345 / 1.9621 | 849.41 | 1.0390 / 1.7896 | 90 |

- **Two-mesh sensitivity:** Comparing `h = 0.45 mm` and `0.35 mm` shifts stiffness and percentile stresses by `<= 4%`, whereas raw corner peaks (`697–915 MPa`) remain mesh-sensitive; two voxel sizes alone do not constitute formal convergence (`>= 3` meshes required).
- **Finding:** At uniform `rho = 0.25`, all four topologies fail raw acceptance (`SF_raw < 1.5`) at stair-stepped skin–lattice junctions in the arm-root bend, with Diamond strongest on stiffness and raw SF, and I-WP highest in `S13` shear.

---

## 7. Graded Diamond & P0–P4 Verification (`cycle_graded_diamond`, `cycle_graded_diamond_verification_20261202`)
- **Graded Diamond (`L = 10.0 mm`, `h = 0.45 mm`, `rho = 0.24 -> 0.36`):** From `cycle_graded_diamond/graded_diamond_results.json`, `skin = 204,778` C3D10 (`38` distorted in datacheck, `SF_raw = 1.8249`, `SF_p99.9 = 2.2086`) and `lattice = 151,357` C3D8 (`0` distorted, `max_vm = 496.56 MPa`, `SF_raw = 1.7773`, `SF_p99.9 = 2.2382`, `0` elems `< 1.5`), giving `mass = 0.27212 kg` and `k = 7,125.85 N/mm`. Note: single-component filtering dropped `462` peripheral voxels.
- **Verification P1–P2 (`cycle_graded_diamond_verification_20261202`):**
  - `p1_skin_mesh` (`skin_v2_compact`): `365,756` C3D10 with `0` non-positive 18-pt Jacobians across `6,583,608` checks (`Q_min = 0.12534`, `AR_max = 6.6473`).
  - `p2_distload_tie060_verify`: switched bearing load from nodal `CLoad` to uniform quadratic `*Dsload TRVEC` (`tie_unmatched_nodes = 8` in `.dat`), giving `mass = 0.272131 kg`, `k = 7,014.39 N/mm`, `SKIN SF_raw = 1.7429 / SF_p99.9 = 2.1106`, and `LATTICE max = 564.30 MPa` (`SF_raw = 1.5639 / SF_p99.9 = 2.2409`, `0` `< 1.5`).

---

## 8. Final Cycle Tier-1 Matrix (`cycle_final_20261202/04_Simulations_Tier1/`)
- **Skin (`skin_v2_lite`, `03_Skin_Mesh/skin_mesh.inp`):** `325,816` C3D10 (`0.211025 kg`) with `0` non-positive 18-pt Jacobians across `5,864,688` checks; however, Abaqus datachecks still flag `64` distorted tetrahedra (`30` with quality `< 0.01`, min `8.6e-5`), so the skin mesh is not defect-free.
- **Matrix scope:** `17` decks (`h = 0.45 mm`, `L = 10.0 mm`, `*Dsload TRVEC = 13.239946 MPa`) built with `Method 1` skin-anchored connectivity (`0` untied cavity nodes by our own scan; `1–11` untied secondary nodes reported in Abaqus `.dat` logs). `16/17` jobs solved (`F/M` residuals `9.46e-10` to `6.79e-9`); `final_splitp_r50` (`3,099,270` DOF) hit `OOM_AT_13GB_LIMIT`.
- **Key global `h = 0.45 mm` results (`DONE.md`, `tier1_summary.json`):**
  - `final_diamond_graded_24_36`: `m = 0.276557 kg`, `k = 7,053.04 N/mm`, `lat SF_raw = 1.5604` (`0` `< 1.5` at `0.45 mm`), `lat SF_p99.9 = 2.2529`, `skin SF_raw = 1.7451`.
  - `final_diamond_unif_isomass`: `m = 0.276556 kg`, `k = 6,671.29 N/mm`, `lat SF_raw = 1.2314` (`26` `< 1.5`), `lat SF_p99.9 = 1.7426`, `skin SF_raw = 1.6962` (grading adds `+26.7%` raw lattice SF and `+5.7%` stiffness at identical mass on the `h = 0.45 mm` grid).
  - `final_iwp_r35` (`m = 0.298605 kg`, `lat SF_raw = 1.7021`, `skin SF_raw = 1.7915`); `final_diamond_r35` (`k = 7,404.63 N/mm`, `lat SF_raw = 1.5804`, `lat SF_p99.9 = 2.3643`).
- **Acceptance status: Not Concluded.** Although `final_diamond_graded_24_36` gives `SF_raw = 1.5604` at `h = 0.45 mm`, refined `h = 0.20 mm` submodels exceed `588 MPa` at a stair-stepped skin–lattice corner (Section 9).

---

## 9. Final Cycle Tier-2 Verification (`cycle_final_20261202/05_Verification_Tier2/`)
- **27 thin-wall cantilevers (`thinwall_bench_results.json`):** Analytical check (`RF3 = -P_tip` within `1e-6 N`). `C3D8` over-predicts deflection (`+41.5%..+95.9%`) at `N_z = 1` and suffers shear locking (`-12.5%..-22.3%`) at `N_z = 2..3`; `C3D8I` (`-3.63%..-5.84%`, `S11 = 23.71 MPa`) and `C3D20R` (`-3.90%..-5.54%`, `S11 = 24.90 MPa` vs `25.0 MPa` analytical) match Timoshenko theory closely.
- **Local `h = 0.20 mm` submodels (`tier2_submodel_summary.json`, Graded hotspot `[102.575, -0.225, 66.576]`):**
  - `sub_h020_box7_c3d8`: `lat_int_max = 665.38 MPa` (`SF_raw = 1.3264`), `p99.9 = 509.49 MPa` (`SF_p99.9 = 1.7322`).
  - `sub_h020_box10_c3d8`: `lat_int_max = 665.70 MPa` (`SF_raw = 1.3257`), `p99.9 = 458.59 MPa` (`SF_p99.9 = 1.9245`).
  - `sub_h020_box7_c3d8i`: `lat_int_max = 676.46 MPa` (`SF_raw = 1.3046`), `p99.9 = 512.79 MPa` (`SF_p99.9 = 1.7210`).
- **Global `h = 0.35 mm` memory checks (`tier2_h035_log.json`):** Both Graded (`3.46M` DOF, `13,159 MB`) and Diamond 35% (`3.82M` DOF, `15,008 MB`) exceeded the `13 GB` PAMG cap (`SKIPPED_OVER_13GB_ENVELOPE`).

---

## 10. Printability Audit Status (`06_Printability/`, `wall_thickness_results.txt`)
- **Old 3D EDT (`final_printability.json`) WITHDRAWN:** Audited on the `h = 0.45 mm` voxel grid, which imposes a hard `2h = 0.90 mm` quantization floor (flat `0.45 mm` test wall measured `0.90 mm`). Internal powder-drainage throats remain **unverified**.
- **Unit-cell local wall thickness (`D:\Claude\validation\wall_thickness_results.txt`, `L = 10 mm`, `h = 0.0625 mm`, step `0.125 mm`):** Compared against Tok & Fedai `[1]` (**min wall `1.143 mm`**, **min feature `0.635 mm`**), Diamond at `20% / 24% / 35% / 50%` measures median `0.438 / 0.562 / 0.938 / 1.312 mm` (`p05`: `0.438 / 0.438 / 0.688 / 1.188 mm`; fraction `< 1.143 mm`: `100% / 100% / 100% / 1.9%`; `< 0.635 mm`: `100% / 100% / 0.0% / 0.0%`). Thus Diamond `24–36%` satisfies the `0.635 mm` feature floor at `35%` (`p05 = 0.688 mm`) but falls below the `1.143 mm` minimum wall criterion of `[1]`.

