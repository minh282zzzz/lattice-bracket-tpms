# P0 Independent ODB Audit — `graded_diamond_L10_h045.odb`

**Date:** 2026-12-02  
**Audited Model:** `D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond\graded_diamond_L10_h045.odb` (opened `readOnly=True` via Abaqus Python 2.7 `odbAccess`)  
**Machine-Readable Outputs:** `p0_independent_audit.json`, `input_provenance.json`  
**Viewer Comparison Plots:** `p0_lattice_nodal_extrap_iso.png`, `p0_lattice_quilt_iso.png`, `p0_hotspot_nodal_zoom.png`, `p0_hotspot_quilt_zoom.png`

---

## 1. Input Provenance & Versions Verified
All input files were hashed (`SHA-256`) and timestamped prior to running P0–P4 (`input_provenance.json`):
- `graded_diamond_L10_h045.inp`: `59,220,029` bytes (`2026-12-02 00:43:43`, SHA-256 `7ee9428b8472d614`)
- `graded_diamond_L10_h045.odb`: `173,827,580` bytes (`2026-12-02 00:49:00`, SHA-256 `8e8bbae68b177449`)
- `skin_mesh_clean/skin_mesh.inp`: `31,693,007` bytes (`2026-12-02 00:33:47`, SHA-256 `5bfc669784821162`)

Confirmed INP/Solver setup matches `L = 10.0 mm`, `h = 0.45 mm`, `rho_base = 0.20`, `rho_mid = 0.24`, `rho_hot = 0.36`, `blend = 2.0 mm` (note: outdated header docstrings in `build_graded_diamond.py` still mention `L = 9.5` and `0.18–0.38`; tracked for documentation fix in Section 8).

---

## 2. Step Completion, Field Completeness & Stress Audit
- **Step / Increment:** `Step: Load`, 2 frames total (`Increment 0` at `t = 0.0`, `Increment 1` at `Step Time = 1.0`).
- **Element & IP Completeness:**
  - `SKIN-1` (`C3D10`): `204,778` elements × `4` IPs = **`819,112`** `INTEGRATION_POINT` records (`0` wrong IP counts, `0` duplicates, `0` non-finite).
  - `LATTICE-1` (`C3D8`): `151,357` elements × `8` IPs = **`1,210,856`** `INTEGRATION_POINT` records (`0` wrong IP counts, `0` duplicates, `0` non-finite).
- **Peak Integration-Point Stress & Safety Factor (`σ_y = 882.528 MPa`, allowable `SF ≥ 1.5` = `588.352 MPa`):**
  - **`SKIN-1`:** max IP Mises = **`483.6031 MPa`** at **`SKIN-1.168158`**, `IP #3`, IP coord `(103.4426, -5.0192, 25.9716) mm` (elem centroid `(103.5775, -4.8830, 26.0950) mm`), **`SF_raw = 1.8249`**, `p99.9 = 399.5795 MPa` (`SF_p99.9 = 2.20864`), `0` elements below `SF 1.5` or `1.65`. Matches `graded_diamond_results.json` (`483.6 MPa / 1.8249`).
  - **`LATTICE-1`:** max IP Mises = **`496.5551 MPa`** at **`LATTICE-1.10114306`**, `IP #6`, IP coord `(104.0549, 5.9451, 67.6064) mm` (elem centroid `(103.9250, 6.0750, 67.4765) mm`), **`SF_raw = 1.7773`**, `p99.9 = 394.3100 MPa` (`SF_p99.9 = 2.23816`), **`0` voxels `< SF 1.5` (`> 588.352 MPa`)** and **`0` voxels `< SF 1.65` (`> 534.865 MPa`)**. Exact match to JSON.

### Root Cause of Viewer (`765.7 MPa`) vs. IP Max (`496.56 MPa`) vs. Quilt (`467.4 MPa`)
- **`496.56 MPa`** (`p0_independent_audit.json` & `post_graded_diamond.py`) is the **maximum unextrapolated Gauss integration-point (`±1/√3`) von Mises stress** in `LATTICE-1.10114306`.
- **`765.7 MPa`** (`p0_lattice_nodal_extrap_iso.png`) occurs because Abaqus/Viewer's default `EXTRAPOLATE_AVERAGE_COMPUTE` contour setting **trilinearly extrapolates** 8 Gauss-point stress components outward by `√3 ≈ 1.732×` to the corner nodes before nodal averaging (`75%`), magnifying bending/corner gradients at stepped outer `C3D8` voxel corners (`LATTICE-1.10114306` region).
- **`467.4 MPa`** (`p0_lattice_quilt_iso.png`, `contourType=QUILT`) averages element Gauss stress onto each element face without inter-element nodal smoothing.

---

## 3. Kinematics, Force Equilibrium & Moment Equilibrium (`Origin = (0, 0, 0)`)
- **Displacements:**
  - Mean displacement of `4,934` `RING_NODES` along force unit vector `(1/√2, 0, -1/√2)`: **`0.793849 mm`** → stiffness `k = 5656.8542 / 0.793849 =` **`7,125.85 N/mm`** (matches JSON `0.79385 mm` / `7125.85 N/mm`).
  - **Distinct global `max_U`:** **`1.479714 mm`** (`U_vec = (+1.479553, -0.000621, +0.021769) mm`) at **`SKIN-1.1546`** near the lower outer lug tip `(111.5398, 0.0, 0.0104) mm`. *Note:* global max displacement is nearly twice `mean_ring_U_along_F` because of downward-and-forward rigid rotation of the lower lug under the `(4000, 0, -4000) N` offset load.
- **Unrounded Static Force & Moment Equilibrium (`(0, 0, 0)` origin):**
  - Applied nodal force sum (`.inp` `*Cload` × `4,934` nodes): `[+4000.000214, 0.0, -4000.000214] N` (`8` significant digit rounding per node in `.inp`).
  - Bolt `RF` sum (`BOLT_NODES`): `[-4000.000207, +3.89e-6, +4000.000237] N` → unrounded force residual `[+7.20e-6, +3.89e-6, +2.25e-5] N`, exact relative error = **`4.23e-9`** (`0` reaction force anywhere outside `BOLT_NODES`).
  - Applied moment about `(0, 0, 0)`: `[+1.10e-11, +497,487.784980, +1.10e-11] N·mm`.
  - Reaction moment about `(0, 0, 0)`: `[-6.20e-5, -497,487.785539, +2.50e-5] N·mm` → unrounded moment residual `[-6.20e-5, -5.59e-4, +2.50e-5] N·mm`, exact relative error = **`1.13e-9`**.

---

## 4. Volume & Mass Reconciliation (`0.4387 g` Discrepancy Resolved)
| Source | Skin Vol (`mm³`) | Lattice Vol (`mm³`) | Total Mass (`kg`) | Explanation |
|---|---:|---:|---:|---|
| Pre-solve linear corner estimate (`est_pre_solve_linear_mass_kg`) | `47,535.80` | `13,792.41` (`count×h³`) | **`0.271684`** | 4-corner straight-edge tet volume drops curved `R8`/`R4.75`/`R2.60`/fillet cap volume (`−99.03 mm³` = **`−0.4387 g`**) |
| **Undeformed 4-GP curved quadratic `C3D10` integral** | **`47,634.8290`** | `13,792.4066` | **`0.272123`** | Exact quadratic `C3D10` Gauss quadrature directly on `.inp` (`0` negative GP `det J`) |
| Abaqus ODB `EVOL` (`Increment 0` undeformed) | **`47,634.8290`** | `13,792.4061` | **`0.272123`** | Identical to undeformed 4-GP integral |
| Abaqus ODB `EVOL` (`Increment 1` deformed) | **`47,634.8290`** | `13,792.4061` | **`0.272123`** | Identical to Inc 0 to 4 decimals |

**Finding & Remediation:** `graded_diamond_results.json` currently stores `est_total_mass_kg = 0.27168` alongside `mass_full_kg = 0.27212` without clarifying that `0.27168` omitted the quadratic mid-edge curvature (`−99.03 mm³` / `0.44 g`). Future post-processors must label these explicitly as `est_pre_solve_linear_mass_kg` vs `verified_undeformed_curved_mass_kg` vs `odb_evol_mass_kg`.
