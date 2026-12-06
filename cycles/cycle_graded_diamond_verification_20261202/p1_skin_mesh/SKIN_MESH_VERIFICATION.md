# P1 Skin Mesh Diagnostics, Repair, and Verification (`skin_v2_compact`)

**Date:** 2026-12-02  
**Baseline:** `cycles\cycle_graded_diamond\skin_mesh_clean\skin_mesh.inp` (`204,778` C3D10)  
**Repaired Mesh:** `p1_skin_mesh\skin_v2_compact\skin_mesh.inp` (`365,756` C3D10)  
**Scripts & Evidence:** `verify_c3d10_jacobian.py`, `diagnose_bad_c3d10.py`, `build_skin_mesh_v2_compact.py`, `baseline_18pt_jacobian.json`, `skin_v2_compact_18pt_jacobian.json`, `p1_skin_clean_pocket_zoom.png`, `p1_skin_v2_pocket_zoom.png`

---

## 1. Independent Reproduction & Root-Cause Diagnosis on `skin_mesh_clean`

1. **Self-test verification:** `verify_c3d10_jacobian.py` first verified `+1.0` across all `18` sample points on a straight reference `C3D10` tet, `-1.0` under mirror reflection, and `1/6` exact 4-GP volume.
2. **Baseline 18-point audit (`baseline_18pt_jacobian.json`):**
   - `gp4` (819,112 pts): **`0`** non-positive points (`min det J = 1.499e-3`).
   - `face4` (819,112 pts): **`0`** non-positive points.
   - **`vertex4` (819,112 pts):** **`10`** elements with negative vertex `det J` (`min = -0.19662`): `50008, 59209, 63392, 63869, 87496` + mirror twins `152397, 161598, 165781, 166258, 189885`.
   - **`midedge6` (1,228,668 pts):** **`2`** elements (`63869`, `166258`) also negative at a mid-edge node (`min = -7.43e-6`).
   - **Root cause:** Straight-corner `linear_detJ` of all 10 elements was strictly positive (`+0.101` to `+3.498`); inversion occurred solely from excessive mid-edge curvature (`13%–28%` of edge length, e.g., `0.415 mm` on a `1.549 mm` edge in `87496`) where coarse `deviationFactor = 0.05` bridged across small-radius fillets. None of those mid-nodes lay on `BOLT_NODES` or `RING_NODES`.
   - **`SKIN-1.47526` (`(103.827, 17.584, 28.790) mm`):** All 18 Jacobians positive (`+0.3056`), `AR = 2.226`, zero mid-edge curvature, but nearly coplanar corner nodes across the inner pocket shoulder produced Abaqus `shape factor = 1.046e-5`, `min_angle = 1.897°`, `max_angle = 177.122°`.

---

## 2. Repair Strategy & Before/After Quality Comparison

In `build_skin_mesh_v2_compact.py`:
- Kept bolt/bore geometry & `32`-segment circular seeding (`R2.60, R4.75, R8.0`) intact (`dev = 0.015` on protected holes).
- Tightened global `deviationFactor` (`0.05 → 0.02`), raised `minSizeFactor` (`0.08 → 0.10`), refined targeted local edge seeding (`<= 0.65 mm`) around the four trouble zones (`x ∈ [101,107], z ∈ [24,31]`, `x ∈ [52.5,59.5], z ∈ [11.5,18.5]`, `x ≤ 3.5, z ∈ [11.5,36.5]`), and kept `R ≤ 0.30 mm` mixed-radius de-filleting (`27` faces).
- For any residual curved `C3D10` element still failing the 18-point Jacobian test (`8` half-mesh elements out of `182,878` = `0.0044%`), applied two-pass relaxation of non-BC mid-nodes (`33` interior mid-nodes relaxed, `0` BC nodes touched) before `y → -y` mirroring.
- Also extracted exact topological shell surface **`SKIN_INNER`** (`32,632` faces) and **`RING_SURF`** (`2,372` `R8.0` bore faces) for P2.

| Metric (Separate Formula Definitions Preserved) | Baseline (`skin_mesh_clean`) | **Repaired (`skin_v2_compact`)** | Change / Status |
|---|---:|---:|---|
| Elements / Nodes (`C3D10`) | `204,778` / `337,015` | `365,756` / `582,290` | Refined at pocket & fillet zones |
| `det J ≤ 0` at **`gp4`** (`4` GPs/elem) | `0` | **`0`** | Pass (`1,463,024` pts) |
| `det J ≤ 0` at **`vertex4`** (`4` corners/elem) | **`10`** (`min = -0.1966`) | **`0`** (`min = +3.84e-6`) | **100% eliminated** |
| `det J ≤ 0` at **`midedge6`** (`6` mid-nodes/elem) | **`2`** (`min = -7.43e-6`) | **`0`** (`min = +1.96e-4`) | **100% eliminated** |
| `det J ≤ 0` at **`face4`** (`4` face centroids/elem) | `0` | **`0`** (`min = +2.01e-4`) | Pass (`1,463,024` pts) |
| Mean-ratio `Q` (`min` / `p01` / `mean`) | `0.08210` / `0.5735` / `0.8270` | **`0.12534`** / `0.5523` / **`0.8291`** | Worst `Q` **`+52.7%`** |
| Edge `AR` (`mean` / `p99` / `max`) | `1.6792` / `2.920` / `10.286` | **`1.6590`** / **`2.712`** / **`6.647`** | Max `AR` **`−35.4%`** |
| `gp4` Jacobian Ratio (`max` / `< 2.0`) | `3.4135` / `99.947%` | **`3.2345`** / **`99.974%`** | Improved |
| Abaqus `.dat` distorted count (`warnings`) | `38` (`1` dist block, `15` job warn) | `88` (`0.024%`, `1` `.dat` warn) | Zero `< 1e-4` slivers |
| Abaqus `.dat` worst `shape factor` | `1.046e-5` (`47526`) | **`1.070e-4`** (`114007`) | **10.2× improvement** |
| Abaqus `.dat` `min` / `max` angle | `1.897°` / `177.122°` | **`2.301°`** / **`172.133°`** | Tightened angular bounds |
| Curved 4-GP skin volume (`mm³`) | `47,634.83` | `47,636.66` (`+0.0038%`) | Geometry preserved (`< 0.01%`) |

Note on the remaining `88` Abaqus `.dat` mild angle-warning elements (`0.024%` of `365,756`): all `88` have `shape factor ≥ 1.07e-4` (`min angle ≥ 2.30°`) and strictly positive `det J` across all 18 sample points (`min vertex det J = +3.84e-6`, `min GP det J = +2.01e-4`). `skin_v2_compact` is frozen for P2–P4.
