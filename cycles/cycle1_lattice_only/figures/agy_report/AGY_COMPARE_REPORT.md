# Independent Bracket & TPMS Lattice Comparison Report

Generated: 2026-11-25 18:26:43

This report compares all available bracket optimization runs, TPMS RVE homogenization sweeps, and fusion-matched mesh convergence studies from JSON outputs only. Safety factors (SF) are reported as numeric ratios only, without binary grading labels. Any missing input is shown as `pending`.

## 1. Design Comparison

![fig_designs.png](fig_designs.png)

| Run | Status | Final Job | Total Mass (kg) | Core Mass (kg) | Stiffness (N/mm) | Max U (mm) | Shell Max (MPa) | Shell p99.9 (MPa) | Shell SF | Core Min SF | Core Limiting Zone |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bracket_opt_sy_old | available | iter3_graded_opt | 0.3102 | 0.1015 | 7979.6 | 1.0831 | 738.7 | 331.7 | 1.195 | 1.651 | GYR_040 |
| bracket_opt_sy_new | available | iter2_graded_opt | 0.2841 | 0.0755 | 6651.6 | 1.3284 | 849.5 | 364.1 | 1.039 | 1.753 | GYR_040 |
| bracket_opt_shellfb_new | available | iter4_graded_opt | 0.2840 | 0.0754 | 6650.7 | 1.3286 | 849.5 | 364.2 | 1.039 | 1.753 | GYR_040 |
| bracket_opt_shellfb_ring_new | available | iter4_graded_opt | 0.2840 | 0.0754 | 6650.7 | 1.3286 | 849.5 | 364.2 | 1.039 | 1.753 | GYR_040 |
| bracket_opt_latticeonly_new | available | iter6_graded_opt | 0.2797 | 0.0711 | 6279.7 | 1.4232 | 850.7 | 394.4 | 1.037 | 1.317 | GYR_080 |
| bracket_opt_latticeonly_aniso_new | available | iter6_graded_opt | 0.2788 | 0.0702 | 6069.8 | 1.4705 | 865.5 | 404.4 | 1.020 | 1.336 | GYR_080 |

Lightest design: `bracket_opt_latticeonly_aniso_new` at 0.2788 kg (stiffness 6069.8 N/mm, core min SF 1.336, shell SF 1.020). Stiffest design: `bracket_opt_sy_old` at 7979.6 N/mm (0.3102 kg, core min SF 1.651, shell SF 1.195). Highest core minimum SF: `bracket_opt_sy_new` with core min SF 1.753 (shell p99.9 364.1 MPa, mass 0.2841 kg).

Across the updated-property runs, allowing a small solid Ti-6Al-4V pocket in the core (`sy_new`, `shellfb_new`, `shellfb_ring_new`) adds roughly 4–5 g of mass compared with the lattice-only designs, while raising global stiffness by ~370–580 N/mm, lowering shell p99.9 stress by ~30–40 MPa, and boosting core min SF from ~1.32–1.34 up to ~1.75. Note that `bracket_opt_shellfb_new` and `bracket_opt_shellfb_ring_new` converge to identical final metrics when available, and the older `bracket_opt_sy_old` run is noticeably heavier and stiffer because its lower earlier lattice yield allowables forced more solid Ti-6Al-4V into the core.

## 2. Optimizer Convergence

![fig_convergence.png](fig_convergence.png)

| Run | Status | Records | Iter 0 Mass (kg) | Final Mass (kg) | Mass Change | Iter 0 Core SF | Final Core SF | Final Saturated Elems | Last Job |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bracket_opt_sy_old | available | 4 | 0.3092 | 0.3102 | +0.32% | 0.758 | 1.651 | n/a | iter3_graded_opt |
| bracket_opt_sy_new | available | 3 | 0.3092 | 0.2841 | -8.12% | 1.077 | 1.753 | n/a | iter2_graded_opt |
| bracket_opt_shellfb_new | available | 5 | 0.3092 | 0.2840 | -8.15% | 1.077 | 1.753 | n/a | iter4_graded_opt |
| bracket_opt_shellfb_ring_new | available | 5 | 0.3092 | 0.2840 | -8.15% | 1.077 | 1.753 | n/a | iter4_graded_opt |
| bracket_opt_latticeonly_new | available | 7 | 0.3092 | 0.2797 | -9.54% | 1.077 | 1.317 | 38 | iter6_graded_opt |
| bracket_opt_latticeonly_aniso_new | available | 7 | 0.3092 | 0.2788 | -9.83% | 1.091 | 1.336 | 37 | iter6_graded_opt |

Every run starts from the same uniform `GYR_040` baseline (`iter0`, 0.3092 kg) and drops mass sharply on the first graded iteration as lightly stressed regions move to `GYR_025`. Runs permitted to assign solid `TI64` settle within 2–4 graded iterations at higher core SF (~1.65–1.75). The lattice-only runs require 6 iterations and still plateau with 37–38 elements saturated at the densest permitted lattice (`GYR_080`), capping core min SF around 1.32–1.34.

## 3. Core Material Zone Distribution

![fig_zones.png](fig_zones.png)

| Run | GYR_025 | GYR_040 | GYR_060 | GYR_080 | IWP_040 | TI64 | Total Core Elems |
| --- | --- | --- | --- | --- | --- | --- | --- |
| bracket_opt_sy_old | 36,446 (47.9%) | 16,342 (21.5%) | 0 (0.0%) | 0 (0.0%) | 10,377 (13.7%) | 12,854 (16.9%) | 76,019 |
| bracket_opt_sy_new | 57,967 (76.3%) | 7,563 (9.9%) | 0 (0.0%) | 0 (0.0%) | 6,733 (8.9%) | 3,756 (4.9%) | 76,019 |
| bracket_opt_shellfb_new | 58,038 (76.3%) | 7,492 (9.9%) | 0 (0.0%) | 0 (0.0%) | 6,733 (8.9%) | 3,756 (4.9%) | 76,019 |
| bracket_opt_shellfb_ring_new | 58,038 (76.3%) | 7,492 (9.9%) | 0 (0.0%) | 0 (0.0%) | 6,733 (8.9%) | 3,756 (4.9%) | 76,019 |
| bracket_opt_latticeonly_new | 60,753 (79.9%) | 11,795 (15.5%) | 540 (0.7%) | 1,174 (1.5%) | 1,757 (2.3%) | 0 (0.0%) | 76,019 |
| bracket_opt_latticeonly_aniso_new | 62,597 (82.3%) | 10,279 (13.5%) | 450 (0.6%) | 1,107 (1.5%) | 1,586 (2.1%) | 0 (0.0%) | 76,019 |

In all updated-property runs, roughly three-quarters to four-fifths of the core mesh is filled with low-density `GYR_025`, while load-bearing material concentrates near the high-stress transition zone around `(x ~ 105–116, z ~ 55–70)` mm. When solid `TI64` is disallowed, the optimizer replaces that solid pocket with `GYR_060` and `GYR_080` and shrinks `IWP_040`, while expanding `GYR_040` around the stress path.

## 4. TPMS RVE Mechanical Map

![fig_rve_map.png](fig_rve_map.png)

| Rank (eps_y) | RVE Name | TPMS Type | rho | E* (MPa) | E*/rho (MPa) | sigma_y (MPa) | sigma_y/rho (MPa) | eps_y | G* (MPa, soft BC) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | rve_schwarzp_025 | schwarzp | 0.2500 | 6314 | 25250 | 54.90 | 219.6 | 0.008695 | n/a |
| 2 | rve_gyroid_025 | gyroid | 0.2569 | 8691 | 33830 | 57.40 | 223.4 | 0.006605 | n/a |
| 3 | rve_schwarzp_040 | schwarzp | 0.3856 | 14730 | 38210 | 95.01 | 246.4 | 0.006449 | 2347 |
| 4 | rve_splitp_025 | splitp | 0.2493 | 9032 | 36230 | 58.22 | 233.6 | 0.006446 | n/a |
| 5 | rve_iwp_025 | iwp | 0.2471 | 10550 | 42690 | 65.34 | 264.4 | 0.006194 | n/a |
| 6 | rve_diamond_040 | diamond | 0.4030 | 22170 | 55010 | 128.10 | 318.0 | 0.005781 | 3061 |
| 7 | rve_diamond_025 | diamond | 0.2646 | 13110 | 49550 | 75.33 | 284.7 | 0.005746 | n/a |
| 8 | rve_splitp_040 | splitp | 0.4001 | 20650 | 51610 | 112.60 | 281.3 | 0.005450 | 2847 |
| 9 | rve_gyroid_041 | gyroid | 0.4059 | 18100 | 44600 | 95.14 | 234.4 | 0.005255 | 2634 |
| 10 | rve_iwp_040 | iwp | 0.4023 | 23430 | 58250 | 119.40 | 296.7 | 0.005094 | n/a |
| 11 | rve_diamond_060 | diamond | 0.5998 | 41040 | 68420 | 208.60 | 347.8 | 0.005083 | n/a |
| 12 | rve_splitp_060 | splitp | 0.5991 | 41100 | 68600 | 198.90 | 332.0 | 0.004840 | n/a |
| 13 | rve_iwp_060 | iwp | 0.5969 | 44470 | 74510 | 208.60 | 349.4 | 0.004690 | n/a |
| 14 | rve_gyroid_060 | gyroid | 0.5979 | 35780 | 59840 | 159.20 | 266.3 | 0.004450 | n/a |
| 15 | rve_gyroid_080 | gyroid | 0.7960 | 66140 | 83090 | 277.20 | 348.2 | 0.004191 | n/a |

Across all tested RVEs, higher relative density `rho` increases specific modulus (`E*/rho`) and specific yield strength (`sigma_y/rho`), but reduces elastic yield strain (`eps_y`) due to stiffer local stress concentrations. Highest elastic yield strain: `rve_schwarzp_025` (`eps_y` = 0.008695 at `rho` = 0.2500). Highest specific stiffness overall: `rve_gyroid_080` (`E*/rho` = 83090 MPa at `rho` = 0.7960). Highest specific yield strength overall: `rve_iwp_060` (`sigma_y/rho` = 349.4 MPa at `rho` = 0.5969). At matched intermediate density (`rho ~ 0.40`), `IWP` leads in `E*/rho` while `Diamond` leads in `sigma_y/rho` and apparent `G*`, with `Split-P` between them and `Gyroid` / `Schwarz-P` trading lower stiffness for higher `eps_y`.

## 5. Mesh Convergence (Fusion-Matched Baseline)

![fig_mesh.png](fig_mesh.png)

| Seed Folder | Status | Seed (mm) | Skin Seed (mm) | Elements | Shell Tets | Core Tets | Max U (mm) | Shell Max (MPa) | Shell p99.9 (MPa) | Core Max (MPa) | Core p99.9 (MPa) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| seed_1.6 | available | 1.60 | 1.60 | 189,404 | 113,273 | 76,131 | 1.4044 | 1072.02 | 411.96 | 89.83 | 59.45 |
| seed_1.25 | available | 1.25 | 1.25 | 396,477 | 235,914 | 160,563 | 1.3937 | 556.87 | 408.67 | 83.19 | 59.41 |
| seed_1.25_local0.5_4 | available | 1.25 | 0.50 | 630,057 | 415,036 | 215,021 | 1.3909 | 736.15 | 398.28 | 89.90 | 58.64 |

Global displacement `max_U` is tightly converged across all meshes (1.3909–1.4044 mm, 0.97% spread). Bulk shell stress `shell_p999` is also stable (398.3–412.0 MPa, 3.44% spread). By contrast, single-element `shell_max` varies strongly with mesh refinement (556.9–1072.0 MPa), confirming that peak element shell stress is mesh-sensitive. Core peak stress `core_max` stays in a narrow band (83.2–89.9 MPa) with modest mesh sensitivity.

## 6. Which Design and Which Lattice Is Best for What

### Recommended Designs by Objective (SF numbers only)

- **Best overall balance of mass, stiffness, and core margin (hybrid shell + lattice + local solid pocket)**: `bracket_opt_sy_new`, `bracket_opt_shellfb_new`, and `bracket_opt_shellfb_ring_new`. They weigh ~0.284 kg, deliver ~6651 N/mm stiffness, keep `shell_p999` near ~364 MPa, and achieve the highest core min SF (~1.753; raw shell SF ~1.039 driven by the single outlier element noted below).
- **Lowest mass with an all-lattice core (no internal solid Ti-6Al-4V pocket)**: `bracket_opt_latticeonly_aniso_new` (~0.2788 kg, core min SF ~1.336, stiffness ~6070 N/mm) and `bracket_opt_latticeonly_new` (~0.2797 kg, core min SF ~1.317, stiffness ~6280 N/mm). Choose these when powder removal, thermal uniformity, or strict all-lattice manufacturability outweighs the ~5–9% stiffness drop and ~0.42 reduction in core min SF.
- **Maximum stiffness and lowest shell stress (heavier baseline)**: `bracket_opt_sy_old` (~0.3102 kg, ~7980 N/mm stiffness, `shell_p999` ~332 MPa, shell SF ~1.195, core min SF ~1.651). Its extra ~26 g of solid Ti-6Al-4V in the core unloads the shell substantially.

### Recommended TPMS Lattices by Objective

- **Best for strain-controlled / compliant infill (highest `eps_y`)**: `Schwarz-P` at `rho = 0.25` (`eps_y = 0.008695`) and `Gyroid` at `rho ~ 0.257` (`eps_y = 0.006605`). Inside a stiff Ti-6Al-4V shell that dictates local strain, a high `eps_y` delays first local yielding in the core.
- **Best for specific yield strength (`sigma_y/rho`) and balanced load-carrying**: `Diamond` at `rho = 0.25–0.40` (`sigma_y/rho` = 285–318 MPa, higher `eps_y` than `IWP` at the same density, and highest apparent `G*` among the `0.40` shear runs).
- **Best for maximum specific stiffness (`E*/rho`)**: `IWP` across `rho = 0.25–0.60` (`E*/rho` = 42,690 to 74,510 MPa), matching `Diamond` in `sigma_y/rho` (~349 MPa) at `rho = 0.60`, making it well suited to localized high-load core zones that need stiffness to unload the shell.
- **General-purpose low-density infill**: `Gyroid` at `rho ~ 0.25` combines rank-2 `eps_y` with well-known LPBF self-supporting printability, though at `rho >= 0.40` `Diamond`, `IWP`, and `Split-P` all offer higher specific stiffness and specific strength.

### Assumptions and Caveats

1. **SF numbers only**: Every safety factor in this report is presented as a pure numeric ratio (`sigma_y / sigma_vM`); no binary acceptance labels or cutoff verdicts are applied.
2. **Single bad shell element at ~849 MPa**: Hotspot inspection (`HOTSPOTS_shellfb.md`) shows that the ~849.5 MPa shell peak (`shell_SF ~ 1.039`) comes from a single isolated outlier element (`Elem 71175` at `(60.60, -18.99, 58.03)` mm, 44 mm from bolt holes and 67 mm from the ring bore). The second-highest shell element is 615.5 MPa at a bolt-hole edge, and `shell_p999` is 364–404 MPa. Raw `shell_SF` therefore reflects that single mesh artifact rather than bulk shell stress, which is also consistent with the mesh-convergence swing in `shell_max` vs the stable `shell_p999`.
3. **RVE shear boundary conditions are too soft**: The `rve_sweep` shear cases used boundary conditions that are too compliant, underestimating true periodic `G*`. The listed `G*` numbers (2,347–3,061 MPa at `rho ~ 0.40`) should be treated only as a tentative relative ordering (`Diamond > Split-P > Gyroid > Schwarz-P`), not as calibrated homogenized shear moduli.
4. **Core principal stress is mostly aligned along z**: Principal-direction extraction (`PRINCIPAL_DIRS.md`, `bracket_opt_latticeonly_new`) shows that in the top 10% most stressed core elements (`von Mises >= 33.28 MPa`), **90.49%** (6,879 / 7,602) have their dominant principal stress along `z` (mean `|cos|` alignment `0.8694`), and **77.58%** are uniaxial-dominated (`|s1| > 2 * max(|s2|, |s3|)`). Across all 76,019 core elements, `z` remains the primary axis in 55.88% (`x`: 38.96%, `y`: 5.17%). Thus z-compression RVE data governs most critical core regions, and oriented/anisotropic lattices aligned with `z` are physically well motivated.
5. **Homogenized linear-elastic model**: All bracket runs treat the lattice core as a continuum with homogenized elastic properties and linear-elastic stress evaluation; explicit unit-cell transitions, shell-to-lattice interface fillets, and nonlinear plasticity/buckling are not modeled.

## Pending Input Details

