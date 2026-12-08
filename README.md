# Skin–lattice bearing bracket (Ti-6Al-4V, LPBF) with TPMS sheet infill

Finite-element study and DfAM optimization of an LPBF Ti-6Al-4V aircraft bearing bracket (`0.4599 kg` solid baseline) enclosing a triply periodic minimal surface (TPMS) sheet-lattice core inside a continuous `2.0 mm` solid outer shell (`SKIN-1` + `LATTICE-1` tied parts, solved in Abaqus/Standard 2022). All external mounting interfaces—the four bolt holes (`R2.60` / `R4.75`) and the `R8.0 mm` bearing bore (`Fx = +4000 N`, `Fz = -4000 N`, `5,657 N` resultant)—are preserved unchanged. Material yield is `882.5 MPa`, giving a static safety-factor target of `SF >= 1.50` (`von Mises <= 588.4 MPa`).

This repository holds source code and small result files only. CAD, meshes, solver databases and third-party papers are not included.

## Final design (C10)

The final design ([`cycles/cycle10_plan/CYCLE.md`](cycles/cycle10_plan/CYCLE.md)) uses a C¹ cosine-graded **Schwarz Diamond** sheet-lattice core (`L = 12 mm`, `rho = 0.27 -> 0.36` toward the upper arm-root bending/shear hot zone) inside the frozen symmetric `2.0 mm` `C3D10` skin:

- **Mass & stiffness:** `0.2836 kg` (`-38.3 %` vs. `0.4599 kg` solid), bearing-bore stiffness `7,222 N/mm`.
- **Wall thickness & printability:** base-wall 5th percentile `0.675 mm` (`>= 0.635 mm` LPBF minimum feature size); `+Y` build direction (`7.96 %` outer overhang `> 45 deg`); two `Ø3 mm` drain holes (`-0.13 g`, stress unchanged); `2.91–3.23 mm` powder-escape throats.
- **Static margin:** global skin `SF_raw = 1.76` (`500.9 MPa`); body-fitted smooth skin–lattice junction submodel with a `1.0 mm` fillet (`±2.2 mm` box, `h = 0.05 mm`) converges at `525.9 MPa` (`+2.3 %` on `0.07 -> 0.05 mm`, `SF_raw = 1.68`), while the wider `±4 mm` box peaks at `527.6 MPa` (`h = 0.10 mm`, `SF_raw = 1.67`).
- **Buckling & fatigue screen:** reversed-load linear buckling `lambda1 = 15.94`; `10^7`-cycle Goodman screen gives `n = 0.51–0.65` at full `5,657 N` load (full load is a static limit load; `~0.5–0.65x` for `10^7` cycles).

## Key results across milestones

| Design milestone | Core / setup | Mass (kg) | vs. solid | Stiffness (N/mm) | Min SF / status | Details |
|---|---|---:|---:|---:|---|---|
| Solid baseline | Solid Ti-6Al-4V (`103.82 cm^3`) | 0.4599 | 0.0 % | — | `2.215` (smooth) | — |
| Best homogenised (`C6b`) | PBC aniso + `+1.5 mm` local skin | 0.2864 | -37.7 % | 7,946 | `1.670` core (homog.) | [`cycles/cycle6b_pbc_skin15/CYCLE.md`](cycles/cycle6b_pbc_skin15/CYCLE.md) |
| Explicit baseline (`C8`) | Uniform Diamond `L = 8 mm`, `rho = 0.25` | 0.2736 | -40.5 % | 6,975 | `1.265` raw (`1.720` p99.9) | [`cycles/cycle8_real_lattice/CYCLE.md`](cycles/cycle8_real_lattice/CYCLE.md) |
| Graded study (`C9`) | Graded Diamond `L = 10 mm`, `0.24 -> 0.36` | 0.2766 | -39.9 % | 7,053 | `1.560` global raw (walls `< 0.635 mm`) | [`cycles/cycle9_corrected/CYCLE.md`](cycles/cycle9_corrected/CYCLE.md) |
| **Final (`C10`)** | **Graded Diamond `L = 12 mm`, `0.27 -> 0.36`** | **0.2836** | **-38.3 %** | **7,222** | **`1.68` converged smooth (`R_fil = 1.0 mm`)** | [`cycles/cycle10_plan/CYCLE.md`](cycles/cycle10_plan/CYCLE.md) |

## Design cycle pages

Full history from C0 to C10 is indexed in [`cycles/README.md`](cycles/README.md), [`cycles/ALL_CYCLES_SUMMARY.md`](cycles/ALL_CYCLES_SUMMARY.md), and [`cycles/INDEX.md`](cycles/INDEX.md):

- **Stage 1 — Homogenized core & local skin optimization:** [C0 Baseline](cycles/cycle0_baseline_insert_opt/CYCLE.md) · [C1 Ladder](cycles/cycle1_lattice_only/CYCLE.md) · [C2 Domains](cycles/cycle2_multitype_domains/CYCLE.md) · [C3 Merit rule](cycles/cycle3_merit_selection/CYCLE.md) · [C4 Thick skin](cycles/cycle4_thick_skin/CYCLE.md) · [C5 Submodel](cycles/cycle5_voxel_submodel/CYCLE.md) · [C6 Aniso G](cycles/cycle6_aniso_G/CYCLE.md) · [C6b Best homogenized](cycles/cycle6b_pbc_skin15/CYCLE.md) · [C7 Shear-aware](cycles/cycle7_shear_aware/CYCLE.md)
- **Stage 2 — Explicit TPMS core, verification & C10 closure:** [C8 Explicit L=8](cycles/cycle8_real_lattice/CYCLE.md) · [Graded Diamond](cycles/cycle_graded_diamond/CYCLE.md) · [P0–P4 Verification](cycles/cycle_graded_diamond_verification_20261202/CYCLE.md) · [Final Tier-1/Tier-2 Matrix](cycles/cycle_final_20261202/CYCLE.md) · [C9 Corrected](cycles/cycle9_corrected/CYCLE.md) · [**C10 Final**](cycles/cycle10_plan/CYCLE.md) ([`RESULTS.md`](cycles/cycle10_plan/RESULTS.md))

## Layout (follows the order of the study)

| Folder | Content |
|---|---|
| `src/01_geometry_skin_mesh` | Skin-only solid, partitions, symmetric C3D10 skin mesh, Jacobian check, CAD check |
| `src/02_rve_homogenization` | Voxel RVE generators (uniaxial/shear, KUBC, periodic) and property extraction |
| `src/03_homogenized_optimization` | Core optimiser, six successive versions, and the voxel submodel check |
| `src/04_explicit_lattice_model` | Explicit voxel lattice tied to the skin: uniform (8 mm cell) and matrix/graded (10 mm cell) |
| `src/05_postprocessing` | Stress, safety factor, mass and stiffness extraction; CAE assembly; STL export |
| `src/06_verification` | Thin-wall cantilever benchmark, hot-spot submodels, fine-mesh datacheck |
| `src/07_printability` | Wall and throat audit (see known issues) |
| `src/08_figures` | Plots and Abaqus/Viewer renders |
| `src/09_pipeline` | Job queue, disk-safe job lane, resource estimate, results dashboard |
| `results` | Summary JSON files |
| `docs/FILE_MAP.md` | Original file name for every script |
| `cycles` | Scripts and notes of every design cycle C0–C10 as run (index: [`cycles/INDEX.md`](cycles/INDEX.md), summary: [`cycles/ALL_CYCLES_SUMMARY.md`](cycles/ALL_CYCLES_SUMMARY.md)); no meshes or ODBs |

## What the code produces

Figures made by the scripts in each folder (downscaled; full-size originals are not in the repository).

| Stage | Figure | What it shows |
|---|---|---|
| `01_geometry_skin_mesh` | ![](docs/figures/01_skin_half_mesh_partitions.png) | Skin-only half model with partitions |
| `01_geometry_skin_mesh` | ![](docs/figures/01_skin_full_symmetric_mesh.png) | Mirror-symmetric C3D10 skin mesh (frozen, reused by every run) |
| `02_rve_homogenization` | ![](docs/figures/02_tpms_unit_cells_voxel.png) | Voxel C3D8 unit cells of the five TPMS sheets at 35 % density |
| `02_rve_homogenization` | ![](docs/figures/02_rve_anisotropy.png) | Periodic RVE results: E, shear ratio and Zener anisotropy |
| `03_homogenized_optimization` | ![](docs/figures/03_homogenized_design_progression.png) | Mass, stiffness and core SF across optimiser versions S1–S9 |
| `04_explicit_lattice_model` | ![](docs/figures/04_lattice_voxel_mesh_iso.png) | Explicit lattice mesh of the final C10 core: graded Diamond, C3D8 voxels (skin hidden) |
| `04_explicit_lattice_model` | ![](docs/figures/04_lattice_voxel_mesh_zoom.png) | Close-up of the voxel lattice mesh with element edges (`08_figures/render_lattice_mesh.py`) |
| `04_explicit_lattice_model` | ![](docs/figures/04_diamond_density_cells.png) | Diamond sheet wall thickening from 20 % to 50 % density |
| `04_explicit_lattice_model` | ![](docs/figures/04_graded_lattice_side_mises.png) | Graded Diamond lattice core, von Mises (side view) |
| `05_postprocessing` | ![](docs/figures/05_graded_whole_iso_mises.png) | Whole bracket, skin + lattice, von Mises |
| `05_postprocessing` | ![](docs/figures/05_graded_cutY0_mises.png) | Section y = 0 through skin and lattice |
| `06_verification` | ![](docs/figures/06_mesh_and_shear_locking.png) | Thin-wall cantilever benchmark and submodel element comparison |
| `06_verification` | ![](docs/figures/06_smooth_junction_convergence.png) | Junction raw peak vs voxel size: voxel against smooth (filleted) geometry |
| `07_printability` | ![](docs/figures/07_rve_scaling_printability.png) | Yield-strain scaling and unit-cell wall thickness vs density |
| `08_figures` | ![](docs/figures/08_sf_vs_density.png) | Lattice and skin safety factor vs density for all lattice types |
| `09_pipeline` | ![](docs/figures/09_voxel_pipeline.png) | Six-stage graded voxel meshing pipeline |
| `09_pipeline` | ![](docs/figures/09_auto_loops.png) | Closed-loop optimiser and disk-safe verification runner |

## Requirements
Abaqus 2022 (Abaqus Python 2.7 with NumPy/SciPy), Node.js for the RVE generators, Python 3 for the pipeline and charts, Git Bash on Windows.

## Environment variables
Scripts no longer hard-code workstation paths. Set these before running:

| Variable | Meaning | Default if unset |
|---|---|---|
| `LATTICE_PROJECT_ROOT` | Study folder that holds `cycles/`, `rve_sweep/`, ... | the repository root (usually wrong: set it) |
| `BRACKET_CAD_DIR` | Folder with `bracket_shell_and_core.step` | `~/Desktop/Bracket_A_TopOpt_Ti64/03_abaqus/fusion_match` |
| `ABAQUS_BAT` | Abaqus command | `abaqus` (on PATH) |
| `SIMPIPE_BASH` | Git Bash used by `09_pipeline/job_queue.py` | first Git Bash found, then `bash` on PATH |

```powershell
$env:LATTICE_PROJECT_ROOT = 'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125'
$env:ABAQUS_BAT = 'C:\SIMULIA\Commands\abaqus.bat'
```

## Status
- All Python files compile under Python 3. Under Abaqus Python 2.7 only `plot_rve_anisotropy.py` (a Python 3 script) does not.
- JavaScript and shell files pass a syntax check.
- The scripts were renamed for presentation. **They have not been re-run after renaming.**
- Workstation paths are read from environment variables (see above); set them before running.

## Known issues
1. `07_printability/audit_printability_edt.py`: wall thickness is computed as twice the distance transform on the analysis grid, so it can never be smaller than two voxels. Do not use its wall or throat results; measure walls with `07_printability/measure_wall_thickness.py`.
2. `04_explicit_lattice_model/build_lattice_model_matrix_L10.py` has no guards on wall resolution, achieved density or removed voxels (the 8 mm builder has them).
3. Stresses are integration-point values. Peaks at stair-stepped skin–lattice junctions do not converge with voxel size; C10 resolves this with a `1.0 mm` smooth fillet submodel (`±2.2 mm` box converged to `525.9 MPa`, `SF = 1.68`, while the `±4 mm` box peak `527.6 MPa` was run down to `h = 0.10 mm`).
4. Lattice walls in this study (`p5 = 0.675 mm` in C10) clear the `0.635 mm` LPBF minimum feature size, but remain thinner than the `1.143 mm` minimum wall stated by the reference study.
5. `10^7`-cycle Goodman fatigue screening gives `n = 0.51–0.65` at full `5,657 N` load, so the full load is only valid as a rare static limit load.

## Licence
No licence has been chosen yet.
