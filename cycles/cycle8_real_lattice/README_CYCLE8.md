# Cycle 8: real-geometry lattice, separate skin, half model (code ready, NOT solved yet)

## Model
- **Skin:** part `SKIN`, frozen in `skin_mesh/skin_mesh.inp`.
  - C3D10, seed 1.0 mm. It is the y ≥ 0 half of an exactly symmetric mesh: the part is cut at y = 0, and `SKIN_FULL=1` writes the mirrored full mesh instead.
  - Hole circles are seeded with ≥ 48 elements around (≤ 0.6 mm): R2.60 and R4.75 on all 4 bolt holes, and the R8 load bore.
  - CAD slivers (< 0.5 mm edges, < 0.5 mm² faces) are merged with virtual topology. Distorted elements dropped from 7,166 to 71.
- **Lattice:** part `LATTICE`, voxel C3D8 of the real TPMS sheet walls inside the CAD cavity.
  - Uniform ρ 0.25 (calibrated on the cavity voxels), 8 mm cell, h 0.25 mm.
  - Builder stops if: density is off target by more than 2 %, walls are under 2 voxels thick, or the DOF cap is exceeded.
- **Join:** `*Tie` (lattice nodes slave, skin free faces master, tolerance 0.6 mm).
- **Supports and load:**
  - Both faces of all 4 bolt holes fixed.
  - Symmetry BC U2 = 0 on y = 0, on both parts.
  - Half load: (2000, 0, −2000) N as equal nodal forces on the R8 ring.
- **Lattice symmetry:** Schwarz P and I-WP are mirror-symmetric about y = 0, so the half model is exact for them. Gyroid and Diamond are not, so it is an approximation (user-approved).

## Pre-checks (no solve)

| Type | Wall (mm) | Voxels per wall | Half-model elements |
|---|---:|---:|---:|
| Gyroid | 0.654 | 2.62 | 446k |
| Diamond | 0.533 | 2.13 | |
| I-WP | 0.554 | 2.22 | |
| Schwarz P | 0.873 | 3.49 | |

- Wall and voxel checks are from the full-model run; the half model has the same walls.
- Gyroid half-model datacheck: 3.86M DOF; **minimum memory 16.8 GB**, to minimise I/O 33.4 GB. This PC has 16 GB of RAM, so **lower the skin seed to about 1.2 mm before solving** (hole seeds stay).

## How to run (one type at a time; scratch on D:, cleaned after each)
```
abaqus python build_cycle8_model.py <gyroid|diamond|iwp|schwarzp>        # writes <type>/c8_<type>.inp (+ stats)
python ~/.claude/skills/sim-pipeline/scripts/simpipe.py run c8 <root>/cycles/cycle8_real_lattice/<type> 40 d "abaqus job=c8_<type> input=c8_<type>.inp cpus=4 memory=13gb interactive"
abaqus python post_cycle8.py <type>                                      # -> c8_<type>_results.json + CYCLE8_COMPARE.md
abaqus cae noGUI=make_cycle8_cae.py                                      # ONE cycle8.cae: model per type, parts SKIN + LATTICE, mesh, tie, BC, job
```

## Viewing in CAE
- **Results** are not stored inside a `.cae`. Open `c8_<type>.odb` from the same CAE session.
- **Lattice alone:** Display Group → instance `LATTICE-1`.
- **Full part:** ODB Display Options → Mirror about XZ.

## Code
- **Mine** (project root): `build_skin_mesh.py`, `build_cycle8_model.py`, `check_step_geometry.py` (geometry report in `GEOMETRY_CHECK.json`).
- **Codex** (reviewed, compiles under Abaqus Python 2.7, not yet run on an ODB): `post_cycle8.py`, `make_cycle8_cae.py`.
