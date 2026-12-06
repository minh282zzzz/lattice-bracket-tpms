# Skin–lattice bearing bracket (Ti-6Al-4V, LPBF) with TPMS sheet infill

Finite-element study scripts: a 2 mm solid skin around a TPMS sheet-lattice core, solved with Abaqus/Standard 2022.
This repository holds source code and small result files only. CAD, meshes, solver databases and third-party papers are not included.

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
| `cycles` | Scripts and notes of every design cycle C0–C10 as run (index: `cycles/INDEX.md`, summary: `cycles/ALL_CYCLES_SUMMARY.md`); no meshes or ODBs |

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
1. `07_printability/audit_printability_edt.py`: wall thickness is computed as twice the distance transform on the analysis grid, so it can never be smaller than two voxels. Do not use its wall or throat results; measure walls with `07_printability/measure_wall_thickness.py` (throats are not covered yet).
2. `04_explicit_lattice_model/build_lattice_model_matrix_L10.py` has no guards on wall resolution, achieved density or removed voxels (the 8 mm builder has them).
3. Stresses are integration-point values. Peaks at stair-stepped skin–lattice junctions do not converge with voxel size.
4. Lattice walls in this study are thinner than the 1.143 mm minimum wall stated by the reference study; 0.635 mm is its minimum feature size.

## Licence
No licence has been chosen yet.
