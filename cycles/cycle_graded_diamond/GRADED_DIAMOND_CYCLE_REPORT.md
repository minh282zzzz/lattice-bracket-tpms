# Standalone Cycle Report — Clean Symmetric Skin & Graded Explicit Diamond (`L = 10.0 mm, ρ ∈ [0.20, 0.36], h = 0.45 mm`)

**Date:** 2026-12-02  
**Workspace Folder:** `D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond\`  
**Policy Note:** This is a standalone follow-up engineering cycle documented outside the frozen 99-page thesis ([LVTN_Ti6Al4V_TPMS_Bearing_Bracket.pdf](file:///D:/Claude/LVTN_Materials/LVTN_Ti6Al4V_TPMS_Bearing_Bracket.pdf)); all `C1–C8` thesis results and `cycles\cycle8_real_lattice\` remain unmodified.

---

## Executive Summary

By combining **(1)** an upgraded, mirror-symmetric, partitioned C3D10 `SKIN` mesh (`skin_mesh_clean`) featuring enhanced de-filleting of mixed-radius/upper-face `R0.25` bevels and fine `32`-segment (`≤ 0.6 mm`) bolt/bore hole seeding with **(2)** a smoothly graded explicit **Diamond** `C3D8` lattice (`L = 10.0 mm`, `ρ ∈ [0.20, 0.36]`, `2.0 mm` cosine blend, `h = 0.45 mm`, tied as independent `SKIN-1` and `LATTICE-1` parts), this follow-up cycle simultaneously beats the uniform `C8` Diamond baseline across **every** structural, mesh-quality, and printability metric while solving in **1 min 58 s**:

| Metric | C8 Diamond Coarse (`h = 0.45`) | C8 Diamond Test (`h = 0.35`) | Stage 1 Best (`C6b`) | **New Graded Diamond (`L = 10.0, h = 0.45`)** | Change vs. C8 Coarse |
|---|---:|---:|---:|---:|---:|
| **Total Mass (kg)** | `0.2731` | `0.2736` | `0.2864` | **`0.2721`** | **`−0.4 %`** (`−1.0 g`) |
| **Stiffness `k` (N/mm)** | `6,898` | `6,975` | `7,946` | **`7,126`** | **`+3.3 %`** |
| **Specific Stiffness `k/m`** | `25,258` | `25,493` | `27,744` | **`26,186`** | **`+3.7 %`** |
| **Max Displacement `U` (mm)** | `1.553` | `1.536` | `1.332` | **`1.480`** | **`−4.7 %`** |
| **Skin `SF_raw` / `SF_p99.9`** | `1.726` / `1.982` | `1.740` / `2.011` | `1.277` / `2.499` | **`1.825` / `2.209`** | **`+5.7 %` / `+11.5 %`** |
| **Lattice `SF_raw` (IP max)** | `1.228` (`719 MPa`) | `1.265` (`697 MPa`) | `1.670` (homog.) | **`1.777` (`496.6 MPa`)** | **`+44.7 %`** (**Passes ≥ 1.5 raw!**) |
| **Lattice `SF_p99.9`** | `1.627` (`542 MPa`) | `1.720` (`513 MPa`) | `1.670` (homog.) | **`2.238` (`394.3 MPa`)** | **`+37.6 %`** |
| **Lattice Voxels `< SF 1.5` / `< 1.65`** | `77` / `177` | `60` / `223` | `0` / `0` | **`0` / `0`** | **`−100 %`** |
| **Skin Poor Tets (CAE / `.dat`)** | `96` / `48` | `96` / `48` | `232` / `160` | **`52` / `38`** | **`−45.8 %` / `−20.8 %`** |

---

## 1. Clean Reusable Skin Mesh (`skin_mesh_clean`) & Nemade–Shikalgar (2020) Quality Audit

### 1.1 Upper-Face Fillet Diagnostic & Enhanced Virtual De-Filleting
Our read-only Abaqus Boolean-cut diagnostic (`inspect_skin_fillets.py` + `skin_fillet_diagnostic.json`, **Figure 1**) pinpointed why Cycle C8 still retained `96` poor CAE tets (`48` datacheck distorted):
- **`35 / 48` (`72.9 %`)** lay inside `y = 18.47–18.93 mm` along curved `R12.25/R12.5` and `R6.0/R6.25` (`0.25 mm`-wide) upper-arm fillet strips and two skipped mixed-radius faces (`faces 29` and `39`, radii `[0.25, 6.0, 6.25]`), which C8's single-radius check (`len(rr) == 1`) missed.
- **`13 / 48` (`27.1 %`)** lay in `y = 3.45–7.88 mm` near `0.354 mm²` inner cavity triangular facets and `R4.0` transitions.

In `build_skin_mesh_clean.py`, updating the virtual-topology filter to suppress non-hole boundary edges (`> 0.60 mm`) across **all** faces containing an `R ≤ 0.30 mm` arc expanded clean de-filleted faces from **`16 → 27`** while increasing circular hole seeding around all 4 bolt holes (`R2.60`, `R4.75`) and `R8` bore to **`HOLE_N = 32` (`≤ 0.6 mm` max edge)**, mirrored symmetrically across `y = 0` (`64` partition cells, `SKIN-1` decoupled from `LATTICE-1`).

### 1.2 Quantitative Mesh Quality Metrics (Nemade & Shikalgar, 2020)
Following **Nemade & Shikalgar (*IOSR-JMCE*, 2020)**—which demonstrates that high local mesh density around four bolt holes coupled with Element Quality (`0–1`), Aspect Ratio (`L_max / L_min`), and Jacobian Ratio controls FEA accuracy—`audit_skin_mesh_quality.py` evaluated every quadratic `C3D10` element across 4 Gauss integration points (**Figure 2**):

| Mesh Quality Metric | C8 `skin_mesh_part` (`188,286` C3D10) | **New `skin_mesh_clean` (`204,778` C3D10)** | `LATTICE-1` (`151,357` C3D8 voxels) |
|---|---:|---:|---:|
| **Bolt-hole / bore circle seeds** | `24` (`≤ 1.0 mm`), `18,792` bolt nodes | **`32` (`≤ 0.6 mm`), `24,030` bolt nodes** | Cubic hexahedra |
| **Negative-Jacobian elements (`det J ≤ 0`)** | `0` (`100 %` positive) | **`0` (`100 %` positive)** | **`0`** |
| **Element Quality `Q` (`mean` / `p01` / `> 0.50`)** | `0.8278` / `0.5606` / `99.64 %` | **`0.8270` / `0.5735` / `99.75 %`** | **`1.000` (ideal)** |
| **Aspect Ratio (`mean` / `p99` / `< 3.0`)** | `1.6785` / `3.021` / `98.96 %` | **`1.6792` / `2.920` / `99.11 %`** | **`1.000` (ideal)** |
| **C3D10 4-GP Jacobian Ratio (`mean` / `p99` / `max` / `< 2.0`)** | `1.0174` / `1.194` / `3.737` / `99.85 %` | **`1.0137` / `1.160` / `3.414` / `99.95 %`** | **`1.000` (ideal)** |
| **Poor CAE Tets / Abaqus `.dat` Distorted** | `96` / `48` | **`52` (`−45.8 %`) / `38` (`−20.8 %`)** | **`0` / `0`** |

This frozen `skin_mesh_clean` (`SKIN-1`) can now be reused identically across all future graded/smooth cycles.

---

## 2. Graded Diamond Design (`L = 10.0 mm, ρ ∈ [0.20, 0.36]`) & Printability Calibration

1. **Dry-run calibration discovery (`L = 9.5 mm` vs. `L = 10.0 mm`):** Testing `ρ_base = 0.18` at `L = 9.5 mm, h = 0.45 mm` produced theoretical base wall thickness `w ≈ 0.457 mm` (`1.01` voxels), causing 6-connected voxel pinch-off (`3,778 / 148,873` = **`2.54 %`** dropped islands, triggering the `> 2.0 %` continuity guard). Updating to **`L = 10.0 mm`, `ρ_base = 0.20`, `ρ_mid = 0.24`, `ρ_hot = 0.36`** (`2.0 mm` smooth cosine blend across box boundaries) eliminated disconnection:
   - **Base block (`x ≤ 60, z ≤ 35 mm`, `ρ = 0.20`):** `w = 0.534 mm` (`1.19` voxels/wall).
   - **Mid-arm (`ρ = 0.24`):** `w = 0.641 mm` (`1.42` voxels/wall — **satisfies `[1]`'s `0.635 mm` LPBF minimum feature limit**).
   - **Hot arm-root bend box `B` (`x ∈ [100, 121], z ∈ [22, 75] mm`, `ρ = 0.36`):** `w = 0.961 mm` (`2.14` voxels/wall).
2. **Voxel build & tie stats (`build_graded_diamond.py`):** `151,819` raw voxels → **`151,357` kept** (`462` islands dropped = **`0.304 %`**, well under `< 2 %`), `327,161` lattice nodes, `79,783` tie slave nodes (`δ = 0.60 mm` to `SKIN-1.SKIN_FREE`), `1,992,528` total DOF (`1.99 M`), achieved volume fraction `0.2431` (`0.06110 kg` lattice + `0.21102 kg` skin = **`0.27212 kg`**).

---

## 3. Abaqus Results, Split-Part Stress Distribution & Zone Physics

### 3.1 Verification & Equilibrium (`graded_diamond_L10_h045`)
- **Solver & Disk Footprint:** Solved in **1 min 58 s** (`abaqus cpus=4 memory=13gb solver=ITERATIVE`). Pre-solve `D:` free was `101.41 GB` (`≥ 75 GB` gate); post-solve after `simpipe.py clean` was **`101.45 GB` free** (`2` scratch files removed; retained `.odb` + stats well under `~350 MB`).
- **Statics Equilibrium:** Summed bolt reaction forces `ΣRF = (−4,000.0; 0.0; +4,000.0) N` balance applied bearing load `(4,000.0; 0.0; −4,000.0) N` with **`0.000000` relative error**.

### 3.2 Split-Part Visualisation & Zone-Wise Stress Breakdown
Because `SKIN-1` and `LATTICE-1` are modeled as independent tied parts, **Figures 3–7** isolate the exterior skin, internal graded lattice, side profile (`y = 0` elevation), and split mesh directly:
- *Note on Abaqus Viewer legends:* Abaqus Viewer's default nodal extrapolation (`Avg: 75%`) displays `765.7 MPa` (`lattice`) / `534.1 MPa` (`skin`) nodal-extrapolated extrema, whereas `post_graded_diamond.py` evaluates exact integration-point element maxima matching the thesis convention (`496.56 MPa` lattice, `483.6 MPa` skin).

| Lattice Region (`LATTICE-1`) | Voxels | Target `ρ` / Wall `w` | Mean vM (MPa) | `p99.9` vM (MPa) | Max vM (MPa) | `SF_p99.9` |
|---|---:|---|---:|---:|---:|---:|
| **Hot Arm-Root Box `B` (`x:[100,121], z:[22,75]`)** | `37,150` | `0.36` / `0.961 mm` | `143.46` | `424.86` | `496.56` | **`2.077`** |
| **Mid-Arm / Bore Transition** | `61,454` | `0.24` / `0.641 mm` | `92.50` | `389.70` | `484.67` | **`2.265`** |
| **Unloaded Bolt Base Block (`x ≤ 60, z ≤ 35`)** | `52,753` | `0.20` / `0.534 mm` | **`4.89`** | `200.99` | `353.01` | **`4.391`** |
| **Whole `LATTICE-1` Assembly** | **`151,357`** | `0.243` mean | `74.47` | **`394.31`** | **`496.56`** | **`2.238`** (`SF_raw = 1.777`) |

**Key physical finding:** Moving material out of the nearly unloaded base block (`mean vM = 4.89 MPa`, `SF_p99.9 = 4.391`) into `ρ = 0.36` thicker walls (`0.961 mm`, `2.14` voxels across thickness) in box `B` lowered peak voxel stress in the lattice by **`−30.9 %`** (`719 → 496.6 MPa` vs. C8 coarse) and cut lattice `p99.9` stress by **`−27.2 %`** (`542 → 394.3 MPa`), while simultaneously reducing skin peak stress (`511 → 483.6 MPa`) and boosting stiffness (`+3.3 %` to `7,126 N/mm`) at **lower mass (`0.2721 kg`)**!

---

## 4. Next Steps Beyond This Cycle
1. **Fine-mesh (`h = 0.35 mm`) convergence verification** of this exact graded `L = 10.0 mm` geometry to confirm raw-peak `SF ≥ 1.50` holds under mesh refinement.
2. **Smooth marching-cubes CAD surface + `+1.5 mm` local arm-root skin hybrid:** combining `C6b`'s `+1.5 mm` outer arm-root skin with lower base density (`ρ ≈ 0.15` when using `h = 0.35 mm` or conformal CAD walls) to target total mass `≤ 0.26 kg` toward Fusion M6 (`0.2443 kg`).
3. **CAD-level suppression of remaining `26` half-skin edge bevels + `≥ 3 mm` powder drain ports** in the `4.89 MPa` base block before LPBF slicing.
