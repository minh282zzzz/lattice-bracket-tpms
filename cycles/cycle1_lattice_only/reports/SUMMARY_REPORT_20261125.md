# LatticeOpt bracket — summary report, 2026-11-25 (afternoon cycle)

Ti-6Al-4V LPBF bearing bracket: a 2 mm solid skin with a lattice core. Loads are Fx = +4000 N and Fz = −4000 N on the ring, and it is fixed at the 4 short bolt holes.
All numbers below come from the run JSON files (see `RESULTS_DASHBOARD.md`).
**SF values are numbers only; SF qualification is deferred by the user, so no pass/fail is given.**
An independent comparison with figures, written by Antigravity, is in `agy_report/AGY_COMPARE_REPORT.md`.

## 1. Headline findings
1. **The shell SF of about 1.04 is not a real design limit.** The 849 MPa peak is one distorted element at (60.6, −19.0, 58.0), far from the bolts and the ring (`HOTSPOTS_shellfb.md`). The next 19 elements are 470–615 MPa, at the edges of the fixed bolt holes. The mesh study confirms it: the shell 99.9th percentile has converged at about 400 MPa (SF about 2.2), while the single peak jumps with the mesh.
2. **Adding shell feedback (solidifying the core behind hot skin) changes nothing**, because no lattice change fixes one bad element. The `shellfb` and `shellfb_ring` designs are identical to `sy_new`.
3. **A lattice-only core works, but not everywhere.** With the skin solid and the core 100 % lattice (gyroid 0.25 to 0.80 plus I-WP 0.40), the design reaches 0.280 kg with core min SF 1.32. About 37–38 elements stay below SF 1.65 even at gyroid 0.80. Density alone can't fix them, because inside a stiff skin the core is strain-controlled and denser gyroid has a *lower* yield strain.
4. **The core stress is strongly directional.** In the 10 % most stressed core elements, the principal stress runs along **z** in 90 % of them, and 78 % are uniaxial-dominated (`PRINCIPAL_DIRS.md`). This points to a z-oriented anisotropic lattice as the next step.
5. **The RVE sweep ranks the lattices.** Diamond is the best all-rounder (highest σy/ρ and E*/ρ at ρ 0.40 of the cubic sheets, and the stiffest in shear). Schwarz P has the highest yield strain, but only along its strong axis, and that suits the z-dominated stress.

![designs](agy_report/fig_designs.png)
![zones](agy_report/fig_zones.png)

## 2. Designs compared (final iteration of each run)

| Design | Core concept | Mass (kg) | Core (kg) | Stiffness (N/mm) | Max U (mm) | Shell max / p99.9 (MPa) | Shell SF | Core min SF |
|---|---|---:|---:|---:|---:|---|---:|---:|
| `sy_old` | Ti64 inserts + I-WP + gyroid, Gibson–Ashby σy | 0.3102 | 0.1015 | 7,980 | 1.083 | 739 / 332 | 1.195 | 1.651 |
| `sy_new` | same, RVE σy | 0.2841 | 0.0755 | 6,652 | 1.328 | 850 / 364 | 1.039 | 1.753 |
| `shellfb_new` / `shellfb_ring_new` | + shell feedback | 0.2840 | 0.0754 | 6,651 | 1.329 | 850 / 364 | 1.039 | 1.753 |
| `latticeonly_new` | **no solid core**, density ladder | 0.2797 | 0.0711 | 6,280 | 1.423 | 851 / 394 | 1.037 | 1.317 |
| `latticeonly_aniso_new` | lattice-only + cubic shear G | 0.2788 | 0.0702 | 6,070 | 1.471 | 866 / 404 | 1.020 | 1.336 |

Reading the table:
- Lattice-only saves about 4.4 g against `sy_new`, but costs 5.6 % stiffness and drops the core min SF from 1.75 to 1.32.
- The cubic-shear model is 3.3 % softer than the isotropic one: assuming isotropy flatters the stiffness slightly.

## 3. Lattice library (RVE, Ti64 walls, linear first yield)

| Lattice | ρ | E* (MPa) | σy (MPa) | εy (%) | σy/ρ | Note |
|---|---:|---:|---:|---:|---:|---|
| Schwarz P | 0.25 | 6,314 | 54.9 | 0.87 | 220 | strong axis only (z) |
| Gyroid | 0.26 | 8,691 | 57.4 | 0.66 | 223 | |
| I-WP | 0.25 | 10,550 | 65.3 | 0.62 | 264 | |
| Diamond | 0.40 | 22,170 | 128.1 | 0.58 | 318 | best all-round at 0.40 |
| Split-P | 0.40 | 20,650 | 112.6 | 0.55 | 281 | |
| Gyroid | 0.41 | 18,100 | 95.1 | 0.53 | 234 | baseline |
| I-WP | 0.40 | 23,430 | 119.4 | 0.51 | 297 | |
| Diamond | 0.60 | 41,040 | 208.6 | 0.51 | 348 | |
| Gyroid | 0.80 | 66,140 | 277.2 | 0.42 | 348 | |

- **Gyroid validation:** E* and the p99 strength agree with Codex's independent block to within 0.3 % (`D:\Claude\codex\results\VALIDATION_codex_lattice_library.md`).
- **The sweep shear values are not usable.** The boundary conditions are too soft: gyroid G* came out at 2,634 MPa against 5,550 MPa from a proper test. A KUBC shear mesher, `rve_check/tpms_rve_mesher3.js`, is written but has not run yet.
- **I-WP 0.40 strength differs between runs:** 119 MPa in the sweep against 142.6 MPa in the earlier `rve_check` run (different mesh resolution). The optimizers used 142.6; recheck it.

![rve](agy_report/fig_rve_map.png)

## 4. Mesh convergence (fusion_match model, whole core gyroid 0.40)

![mesh](agy_report/fig_mesh.png)

| Mesh | Elements | Max U (mm) | Shell max (MPa) | Shell p99.9 (MPa) | Core max (MPa) |
|---|---:|---:|---:|---:|---:|
| 1.6 mm | 189k | 1.404 | 1,072 | 412 | 89.8 |
| 1.25 mm | 396k | 1.394 | 557 | 409 | 83.2 |
| 1.25 mm + 0.5 mm near bolts and ring | 630k | 1.391 | 736 | 398 | 89.9 |
| 1.0 mm (earlier) | 664k | 1.390 | 668 | — | 101.3 |

- **Converged:** displacement and shell p99.9 (both change by less than 3 %).
- **Not converged:** the single peak values (spikes at the bolt-hole edges and at distorted elements). Design from p99.9 or from a mesh-converged local submodel, not from the raw maximum.

## 5. Workflow notes from this cycle
- The disk incident: a 0.5 mm all-edge refinement produced 3.46M elements and 419 GB of I/O, filling C:. Since then there is a mesh size guard (≤ 1M elements), Abaqus scratch is on D:, and the `abaqus_preflight.py` checker (disk and time) predicted 49.9 GB against 49.7 GB measured.
- The automation is packaged as the `sim-pipeline` skill (`simpipe.py` CLI).

## 6. Recommended next steps
1. **Oriented lattice in the z-dominated region.** Use Schwarz P or I-WP with the strong axis along z where the core is uniaxial-dominated (78 % of the hot elements), and Diamond elsewhere at ρ 0.40. Add a "lattice type" dimension to the optimizer ladder instead of density only.
2. **Run the KUBC shear RVEs** (`tpms_rve_mesher3.js`) for all types, then re-run the anisotropic optimizer with real G*.
3. **Recheck I-WP 0.40** at the same resolution as the other RVEs.
4. **Bolt-hole skin:** check the 470–615 MPa band with a local submodel (or a 0.3 mm local seed) before deciding whether the skin needs local thickening.
5. Then turn the final zone map into explicit lattice CAD for print preparation.
