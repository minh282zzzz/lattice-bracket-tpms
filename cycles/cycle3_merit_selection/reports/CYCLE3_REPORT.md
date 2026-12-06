# Cycle 3 report — merit-based lattice selection (2026-11-25)

Ti-6Al-4V LPBF bracket: a 2 mm solid skin with a lattice-only core (the core is never solid).
- Load: Fx +4000 N, Fz −4000 N on the ring.
- **Supports: both faces of all 4 bolt holes** (R 2.60 + R 4.75).
- SF values are numbers only (qualification deferred).
- Runs in the figures: **R1** = cycle 1 (gyroid only, short-hole support), **R2** = cycle 1 design re-run with all-hole support, **R3** = cycle 2 (4 lattice domains), **R4** = cycle 3.

## 1. What cycle 3 changed
Cycle 2 showed that "one density step up" does not fix the hot spot. When an element got a stiffer lattice, its stress rose as **σ ∝ E^α**. The measured α (14,843 changed elements) is a median of **0.45**, and **0.69 in the hot zone (> 80 MPa)**, because the stiff skin dictates the strain there.

Cycle 3 therefore picks, per element, the lattice from the whole library (gyroid, Diamond, Schwarz P and I-WP at 0.25–0.80) with predicted SF = σy,new / [σ·(E_new/E_old)^α]:
- **hot** (SF < 1.65, with a 2.5 mm halo): the lightest lattice that reaches 1.65, else the one with the highest predicted SF;
- **over-safe** (SF > 3.6): the lightest lattice that still reaches 2.5.

It started from the cycle-2 final layout and ran 6 iterations, 21:02–21:15.

## 2. Results

| | R1 cycle 1 | R2 all-hole | R3 cycle 2 | **R4 cycle 3** |
|---|---:|---:|---:|---:|
| Total mass (kg) | 0.2797 | 0.2796 | 0.2788 | **0.2760** |
| Core mass (kg) | 0.0711 | 0.0709 | 0.0702 | **0.0674** |
| Stiffness (N/mm) | 6,280 | 7,211 | 7,239 | 7,171 |
| Max U (mm) | 1.423 | 1.466 | 1.467 | 1.486 |
| Shell p99.9 (MPa) | 394 | 388 | 387 | 404 |
| Shell SF (raw peak, one bad element) | 1.037 | 1.241 | 1.270 | 1.282 |
| **Core min SF** | 1.317 | 1.317 | **1.327** | 1.267 |
| Elements below SF 1.65 | 38 | 38 | 38 | 37 |
| Stiffness / mass (N/mm/kg) | 22,452 | 25,790 | 25,964 | **25,981** |
| Core min SF / mass (1/kg) | 4.71 | 4.71 | **4.76** | 4.59 |

![metrics per iteration](cycles_metrics.png)
![efficiency](cycles_efficiency.png)

**Reading the plots:**
- **Supports (R1 → R2):** +15 % stiffness, which is the largest single gain.
- **Domains (R2 → R3):** small gains.
- **Merit rule (R3 → R4):** 2.8 g lighter (core −4 %) at the same stiffness per kg, but core min SF drops from 1.33 to 1.27.
- In every run the saturated count settles at 36–40 elements after iteration 3.

## 3. Where the lattice went (cycle 3)

| Lattice | Elements | Share |
|---|---:|---:|
| I-WP 0.25 | 58,585 | 77 % (new bulk filler, replacing gyroid 0.25) |
| Diamond 0.25 | 7,718 | 10 % |
| Schwarz P 0.40 | 2,660 | 3.5 % |
| Diamond 0.40 | 2,531 | 3.3 % |
| I-WP 0.40 | 2,267 | 3.0 % |
| Diamond 0.60 | 1,342 | 1.8 % |
| gyroid 0.25 / I-WP 0.60 / gyroid 0.80 / others | 453 / 277 / 127 / 59 | < 1 % each |

![lattice half-cut cycle 3](domain_proposal/lattice_halfcut_y0_cycle3_blended.png)

**What the zone plot shows:**
- I-WP 0.25 now fills the bulk: it is slightly lighter (ρ 0.247) and stronger than gyroid 0.25.
- The arm and the bend keep Schwarz P 0.40, Diamond 0.40/0.60 and I-WP 0.40.
- The gyroid 0.80 strip shrank from 612 to 127 elements.
- The half-cut uses Antigravity's blended field (σ = 2 mm), so walls run continuously across zone borders.

## 4. Stress (contours, Z-up)
![iso](contour_figs/bracket_opt_cycle3_new/mises_iso.png)
![core cut](contour_figs/bracket_opt_cycle3_new/core_mises_cutY0.png)

| Extreme | Location (x, y, z mm) | Value |
|---|---|---|
| Core Mises max | (116.0, −2.1, 53.4), the outer face of the arm, just under the skin | **165 MPa** (cycle 2: 209) |
| Core Tresca max | (114.5, −2.7, 62.5) | 172 MPa |
| Shell Mises max | (60.6, −19.0, 58.0), the known single distorted element | 688 MPa (not a real hot spot) |
| Next shell peaks | (116.0, 4.6, 64.2) arm/bend; (103.7, −5.0, 26.1) the ring/arm junction | 469–471 MPa |

- **Core peak stress fell 21 %** (softer lattices attract less stress), but the hot elements now sit in weaker lattices, so their SF did not improve.
- **The bolt-hole peaks from cycles 1 and 2 are gone** with the all-hole support. The real skin hot spots are the arm/bend and the ring junction, about 470 MPa (SF about 1.9).

## 5. Conclusion
1. **A lattice-only core cannot bring the arm-root core above SF ≈ 1.3–1.4.**
   - It is strain-controlled under the skin (α ≈ 0.69). The best lattice in the library improves σy/E^α by at most about 25 % over gyroid 0.40.
   - Three cycles with different rules all end at 37–38 elements below 1.65.
2. **Best designs:**
   - *lightest*: cycle 3, 0.2760 kg;
   - *best SF per kg*: cycle 2, 0.2788 kg, core SF 1.33.
   - The difference between them is under 1 %.
3. **The skin is fine once the bad element and the bolt-edge supports are removed:** p99.9 about 390–404 MPa, peaks about 470 MPa.
4. **The fix needs to act on the strain itself**:
   - local skin thickening at the arm root (recommended; needs the split skin/core model);
   - an arm geometry change;
   - or accept SF about 1.3 there.
   This is the user's decision.

## 6. Open items
- The periodic-BC RVE (Antigravity, in progress) gives real G* for a shear-correct anisotropic run.
- The split skin/core model is needed for local skin thickening and for clean core plots.
- The single distorted skin element at (60.6, −19.0, 58.0) persists in every run; remeshing that area would remove it.
