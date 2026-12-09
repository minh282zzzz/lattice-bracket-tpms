# PROJECT KNOWLEDGE: single source of truth (text and rules)

Read this before writing any report, slide or thesis on this project. Numbers are **not** typed here: they come from `DATA_SNAPSHOT.md`, which `export_snapshot.py` generates from raw JSON plus `data_status.json`. Formulas below are copied from the **code**, not from any report. Mapping to report chapters and labels lives in the report's own outline file, not here.

Status tags used everywhere: `VERIFIED_FINAL` (C10, may be cited as the result) · `LEGACY_HISTORY` (cite only as history, labelled with its cycle) · `RETRACTED_DO_NOT_USE` · `OOM` / `INVALID` (no result exists) · `SUSPECT_UNCHECKED` (flagged, not yet checked: do not cite) · `LVTN_ONLY` (theory or work planned for the thesis, not done).

---

## 0. Conventions

### 0.1 Version lock
- **Final design = C10** (graded Diamond, L 12 mm, ρ 0.27 → 0.36). DACN v3.3 (EN/VI, 2026-12-09) reports C10 plus GCI, CAE setup views, and literature-fact alignment (`v3.2`–`v3.3`).
- Older PDFs (for example `*_verVie_RQsync.pdf`, v1) stop at C9 and say "fatigue not analysed". They are superseded; do not take text from them.
- Added in C10, not present in C9-era reports: unit-cell wall sweep, smooth body-fitted junction submodel with a 1.0 mm fillet, ρ_hot sweep (step B), Goodman fatigue **screen** (step C), drain holes and overhang (step D), reversed-load buckling (step E).

### 0.2 Extraction rules (state all three for every stress or SF value)
| Item | Allowed values | Default in this project |
|---|---|---|
| (a) Where the value is read | Gauss point (IP) max · element max over IPs · nodal average (`Avg 75 %`) | IP max. Nodal-averaged values from ODB contour legends are **never** quoted as results. |
| (b) Domain | SKIN-1 · LATTICE-1 · WHOLE · INTERIOR (lattice elements ≥ 1.5 mm inside submodel cut faces) | Global: per part. Submodel: INTERIOR. |
| (c) Statistic | raw max · p99.9 · p99 · volume average R | raw max for SF; p99.9 only as a labelled filter. |
| RVE boundary | free-face · KUBC · PBC | PBC for properties. A free-face value must carry the label "free-face". |
| Wall thickness | analytic `w = k_w·ρ·L` · voxel-measured median · voxel-measured p5 | Printability uses **voxel p5** (`unitcell_sweep.json`). Analytic `w` is only the build target. |

Allowable stress: σ_allow = σ_y / 1.5 = 882.528 / 1.5 = **588.352 MPa**. SF_raw = σ_y / σ_max(IP).

### 0.3 Symbols: one symbol, one quantity
| Symbol | Meaning | Do not use it for |
|---|---|---|
| `L` | TPMS unit-cell size (mm) | beam length, RVE edge |
| `L_beam` | thin-wall cantilever length | — |
| `L_RVE` | RVE edge length | — |
| `t_wall` | sheet wall thickness (state analytic / median / p5) | — |
| `w_g` | grading weight 0…1 (cosine blend) | wall thickness, deflection |
| `δ` | deflection | — |
| `ρ` | relative density (volume fraction) | — |
| `h` | element / voxel size | — |
| `k_w` | wall coefficient in `t_wall = k_w ρ L` | stiffness |
| `k` | bracket stiffness F/δ at the ring (N/mm) | — |
| `σ_vM` | von Mises stress | — |
| `σ_1 ≥ σ_2 ≥ σ_3` | principal stresses, **algebraic** order | absolute-value order |
| `λ_1` | first buckling eigenvalue | — |
| `n` | Goodman fatigue factor | — |

### 0.4 Terminology (EN ↔ VI)
skin ↔ vỏ · lattice/core ↔ lõi lattice · junction ↔ mối nối skin–lattice · submodel ↔ mô hình con · tie ↔ ràng buộc tie · graded ↔ phân bậc · unit cell ↔ ô đơn vị · feature size ↔ kích thước đặc trưng in · drain hole ↔ lỗ thoát bột.

---

## 1. Problem
- LPBF Ti-6Al-4V bearing bracket. Solid baseline: 0.4599 kg (103.82 cm³).
- Material (code `rve_sweep.json` material block): E_s 113,763 MPa, ν 0.35, σ_y 882.528 MPa.
- Load: F = (+4000, 0, −4000) N on the R8.0 ring surface (`dsload_trvec_RING_SURF`); resultant 5,657 N; checked moment 5.0×10⁵ N·mm.
- BC: encastre on **both** faces (R2.60 and R4.75) of all four bolt holes.
- Skin: frozen, symmetric, 2.0 mm, C3D10 (`SKIN-1`). Lattice: voxel C3D8 (`LATTICE-1`), global h = 0.45 mm, tied to the skin inner surface.
- Criterion: SF ≥ 1.5 (σ ≤ 588.352 MPa); LPBF minimum feature 0.635 mm.
- **Why SF 1.5 (VERIFIED from tok2025 PDF):**
  - Tok & Fedai state that the safety factor target is "above 1.5 to meet aerospace standards". They do not name the standard.
  - Their own results: Maraging 1.6421 ✅, **Ti6Al4V 1.3201 ❌**, 316L 0.76065 ❌. Only Maraging was printed.
  - This project keeps the same target so the comparison is fair. The research gap: can a solid skin + TPMS core reach 1.5 with Ti-6Al-4V?
  - When comparing with Tok, always state the trade-off and the differences: C10 0.2836 kg vs Tok Ti64 0.2014 kg (+41 %); CAD volume 103.82 vs 109.67 cm³; Abaqus vs Ansys; different peak extraction.
  - If asked where 1.5 comes from, the answer is "Tok's design requirement + the usual aerospace 1.5 ultimate factor". Do not cite a numbered standard.

## 2. Theory (only what the code uses)
| Topic | Formula / model (from code) | Status |
|---|---|---|
| TPMS level sets | `build_global_c10.py::eval_tpms` (below) | VERIFIED_FINAL |
| Sheet wall target | `t_wall = k_w ρ L`, k_w: Diamond 0.267, Gyroid 0.327, IWP 0.277, Schwarz P 0.437, Split-P 0.192 | VERIFIED_FINAL (build target only) |
| Grading | cosine blend `w_g = 0.5 − 0.5 cos(π u)`, ρ = ρ_lo + (ρ_hi − ρ_lo) w_g (`smooth_box_weight`) | VERIFIED_FINAL |
| Homogenisation | voxel RVE, PBC (`src/02_rve_homogenization`), E*/E_s and G*/G_s vs ρ | LEGACY_HISTORY for design (homogenised optimiser), still valid as property data |
| Static strength | von Mises, SF_raw = σ_y/σ_max | VERIFIED_FINAL |
| Buckling | linear eigenvalue, reversed load | VERIFIED_FINAL |
| Fatigue | Basquin + Goodman **screen** at 10⁷ cycles (`stepC/fatigue_screen.py`) | VERIFIED_FINAL as a screen only; full fatigue life = LVTN_ONLY |
| Crack propagation (Paris law, damage tolerance) | — | LVTN_ONLY |
| η_D66 / anisotropic shear factor | — | Must have a Ch4 number if mentioned; otherwise do not write it |

TPMS functions (x = 2π·X/L etc.), copied from code:
```
diamond  : sx sy sz + sx cy cz + cx sy cz + cx cy sz
gyroid   : sx cy + sy cz + sz cx
schwarzp : cx + cy + cz
iwp      : 2(cx cy + cy cz + cz cx) − (cos2x + cos2y + cos2z)
splitp   : 1.1(sin2x sz cy + sin2y sx cz + sin2z sy cx)
           − 0.2(cos2x cos2y + cos2y cos2z + cos2z cos2x)
           − 0.4(cos2x + cos2y + cos2z)
```
DACN Table 2-1 shows all three Split-P terms cleanly across two lines (`v3.1`–`v3.3` verified; an earlier single-line regex in `check_tex.py` caused a false positive, fixed).

## 3. Method: module list (from `src/`, the canonical list)
| # | Module (`src/`) | Status in final pipeline |
|---|---|---|
| M1 | `01_geometry_skin_mesh`: skin-only solid, symmetric C3D10 mesh, Jacobian check | ACTIVE |
| M2 | `02_rve_homogenization`: voxel RVE (uniaxial, shear, KUBC, PBC) | ACTIVE (property data, type selection) |
| M3 | `03_homogenized_optimization`: homogenised core optimiser S1–S9 (C0–C7) | LEGACY |
| M4 | `04_explicit_lattice_model`: voxel TPMS lattice + tie to skin, uniform / graded | ACTIVE (C10 uses `cycles/cycle10_plan/build_global_c10.py`) |
| M5 | `05_postprocessing`: IP stress, SF, mass, stiffness, statics check | ACTIVE |
| M6 | `06_verification`: thin-wall benchmark, hot-spot submodels (smooth junction in `cycles/cycle10_plan/tools/build_smooth_sub_c10.py`) | ACTIVE |
| M7 | `07_printability`: wall / throat audit, overhang, drain | ACTIVE |
| M8 | `08_figures`: plots and renders | ACTIVE (support) |
| M9 | `09_pipeline`: job lane, preflight resource estimate, dashboard | ACTIVE (support) |

DACN v3 numbering must follow this table (VI currently mentions Mô-đun 1–9 in Table 3-1 / Fig. 3-1; EN mentions only Module 1–2 in text). Check both against this list.

## 4. Algorithms (input → steps → output → script)
1. **Skin mesh (M1):** STEP solid → remove core → partition, mirror-symmetric C3D10 → `skin_mesh.inp` frozen and reused. `src/01_*`.
2. **RVE (M2):** TPMS type, ρ, L_RVE → voxelise level set at threshold for ρ → C3D8, PBC → E*, G*, ν*. `src/02_*`.
3. **Explicit lattice (M4):** cavity of skin → voxel grid h 0.45 → level set with graded ρ(x,z) → keep skin-anchored components (≥ 20 voxels, ≥ 3 anchor nodes) → tie (tolerance 0.60 mm) to skin inner surface → guards: DOF ≤ 3.0 M, voxels per wall. `build_global_c10.py`.
4. **Solve + post (M5):** Abaqus/Standard → verify JSON: statics balance, mass per part, ring stiffness, IP max per part, tie unmatched nodes. `cycles/cycle10_plan/tools/post_c10.py`.
5. **Junction submodel (M6):** global ODB boundary displacements → body-fitted smooth lattice with 1.0 mm fillet in box ±2.2 / ±3 / ±4 mm → h 0.10 → 0.07 → 0.05 → INTERIOR raw max. `build_smooth_sub_c10.py`.
6. **Wall sweep (M7):** unit cell, h 0.0625, L 10 → median and p5 wall per ρ → choose base ρ with p5 ≥ 0.635 mm at L 12. `unitcell_sweep.py`.

## 5. Data
→ `DATA_SNAPSHOT.md` only. Regenerate: `set PROJECT_ROOT=<data folder>` then `python docs/export_snapshot.py`.

## 6. Verification, validation, direction check
Framework: ASME V&V 10 (computational solid mechanics) + Roache GCI for mesh error. The edition and wording have not been checked against the standard text; get the standard before citing it.

### 6.1 Verification: are the equations solved right?
| Check | Pass threshold | C10 result | Status |
|---|---|---|---|
| Force / moment balance | rel. error < 1e-6, no reaction outside the bolt holes | 3.2e-9 / 2.0e-9, 0 N outside | ✅ |
| Energy | ALLWK = ALLSE | 2180.82 = 2180.82 mJ | ✅ |
| Tie | unmatched nodes small vs anchors | 10 unmatched | ⚠️ effect not quantified |
| Element choice | C3D8 vs beam theory, ≥ 3 voxels per wall | thin-wall benchmark | ✅ (see DACN Ch4) |
| Global voxel wall resolution | wall / h ≥ 1.9 | 1.92 voxels at h 0.45 | ⚠️ borderline |
| Junction mesh convergence | change on last step < 5 % | box ±2.2: 483.9 → 514.3 → 525.9 MPa (+2.3 %); Roache/Celik GCI: p = 2.59, σ_ext = 534.3 MPa (SF_ext = 1.65), GCI_fine_21 = 1.99 % (Fs = 1.25), asymptotic ratio = 1.023 | ✅ passes with GCI |
| Element type / tie tolerance sensitivity | change < 5 % | 1.7 % / < 0.01 % (C9 study) | ✅ (LEGACY test, same model family) |

### 6.2 Validation: is it the right model of reality?
| Against | What is compared | Result | Status |
|---|---|---|---|
| tok2025 (published) | material, load, BC set-up | E −0.03 %, σ_y +0.28 %, same 5,657 N | ✅ set-up only |
| Independent RVE generator | PBC RVE stiffness | < 3 % | ✅ code-to-code, not experiment |
| Gibson–Ashby / published Diamond Ti64 data | E*/E_s vs ρ trend | — | ❌ source PDFs not local (`gibson1997`, `alketan2019` UNVERIFIED) |
| Physical test (coupon, ISO 13314 compression, or bracket) | — | none | ❌ **not validated experimentally** |

Required sentence in any report: *"The model is verified numerically; experimental validation has not been done."*

### 6.3 Direction check: does the work answer the research questions?
| RQ | Pass criterion | Final evidence | Answered? |
|---|---|---|---|
| RQ1: RVE E, shear anisotropy, yield vs ρ for 5 TPMS | fitted laws for all 5, PBC anisotropy A | `rve_sweep.json`, `rve_periodic.json` | ✅ |
| RQ2: can core topology or density alone lower the core peak inside a fixed 2 mm skin (homogenised)? | SF ≥ 1.5 by core change only | core SF stays 1.267–1.327 (C0–C7) | ✅ answered "no", LEGACY branch |
| RQ3: best explicit topology/density, and does grading beat uniform at equal mass? | equal-mass comparison + final SF ≥ 1.5 | C9 equal-mass study; C10 SF 1.68 / 1.76 | ✅ |
| RQ4: reliability of voxel FE + printability | converged junction peak, p5 wall ≥ 0.635 mm | +2.3 % last step (GCI_fine = 1.99 %, p = 2.59); p5 = 0.675 mm | ⚠️ junction closed with GCI; wall 1.143 mm limit not met |

**Decision log (each change of direction and why):**
- C0–C7 → C8: homogenised core cannot reach SF 1.5 by core changes (RQ2), so resolve the walls explicitly.
- Voxel junction submodel → smooth submodel: the voxel peak grows with refinement (501 → 633 → 718 MPa), a stair-step singularity.
- Coarse EDT wall audit → unit-cell sweep: the EDT cannot resolve below 2h = 0.90 mm.
- C9 (L 10, base 0.24) → C10 (L 12, base 0.27): p5 wall at the C9 base was 0.438 mm, below 0.635.

**Warning signs to stop and check:** a result better than expected; a peak that keeps rising with refinement; a conclusion that changes with a purely numerical parameter (tie tolerance, box size); the need to "tune" without a physical reason.

Per-run procedure: `RUN_CHECKLIST.md`.

## 7. Limits, open anomalies, do-not-cite
**Do not cite** (details in `data_status.json`):
- `final_splitp_r50`: OOM, no result. Any tie-node count or stress for it is invalid.
- `final_splitp_r20`: INVALID (checked against raw `tier1_summary.json`: analytic wall `0.384 mm < h = 0.45 mm`; Method 1 connectivity filter stripped 10.3 % of lattice voxels — `110,692` vs `123,442` for `diamond_r20`, dropping mass to `0.25571 kg`, `k = 5,255 N/mm`, `SF_raw = 0.5519`). Exclude from regressions.
- 3D EDT walls < 0.90 mm in `final_printability.json`: INVALID (checked against raw JSON: `2h = 0.90 mm` resolution floor on `h = 0.45 mm` grid makes `wall_frac_below_0_635 = 0.0` a Nyquist artefact). Use `unitcell_sweep.json`.
- Voxel (staircase) junction submodels (501 → 633 → 718 MPa as h falls): mesh-dependent singularity. LEGACY_HISTORY, not strength.
- Free-face RVE G* (Diamond 3,061 MPa) must not sit next to PBC G (7,972 MPa) without the BC label.

**Resolved / open anomalies (explain or mark open, never invent a cause):**
- "Uniform, same box" peaks are higher than "own-peak box" peaks at every h (666.8 vs 664.9, 802.3 vs 785.7, 972.8 vs 929.6 MPa): RESOLVED as cut-face proximity shift on the exact same singular stair-step voxel `[103.425, 1.125, 65.325]` (`c9_unif_h015_box7_sub.json` vs `pk7`). Remains LEGACY_HISTORY.
- C3D8 with one element through thickness (`Nz = 1`) in the thin-wall benchmark (`+41.5 %` to `+95.9 %` too soft): RESOLVED. Abaqus `C3D8` uses B-bar selective reduced integration (constant element volumetric strain $\bar{\varepsilon}_v$); at `Nz = 1`, antisymmetric bending yields $\bar{\varepsilon}_v = 0$, dropping effective bending modulus from $E$ to $4G/3 = 2E/[3(1+\nu)]$ (theoretical flexibility factor $2.025$, partially offset by shear locking as $dx/t$ grows). At `Nz ≥ 2`, off-neutral elements restore bulk resistance and expose locking (`−4 %` to `−22 %`).
- Lanczos `"SINGULAR BLOCK BETA"` message: RESOLVED. Appeared only in legacy forward-load `c9_buckle_graded.msg` (positive-only search range with no modes below cutoff). Final `c10_buckle_rev.msg` and `c9_buckle_m15.msg` completed with `0` analysis warnings and `0` `SINGULAR BLOCK BETA` messages.
- Thin-wall benchmark `t = 0.641 mm`: explicitly labelled as the **analytic** target $k_w \rho L$ (`v3.3`), distinct from voxel-measured median (`0.562 mm`) and p5 (`0.438 mm`) at $\rho = 0.24$.

**Limits:** fatigue is a screen (n = 0.51–0.65 at full load); the 1.143 mm wall issue is open; no crack-growth analysis; the CAD fillet is not modelled on the full bracket.
