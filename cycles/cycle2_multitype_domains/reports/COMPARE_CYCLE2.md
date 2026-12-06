# Cycle 2 comparison

Source: each run's `opt_history.json`; final means the last saved record. Missing runs or fields are pending; no solver or ODB access is used.

| ID | Run | Description | Status |
| --- | --- | --- | --- |
| C1 | bracket_opt_latticeonly_new | Cycle 1, short-hole support | available |
| BC | bracket_opt_latticeonly_bcall_new | Cycle 1, all-hole support | available |
| C2 | bracket_opt_cycle2_new | Cycle 2, multi-type domains, all-hole support | available |

## Final metrics

| Run | Total mass (kg) | Core mass (kg) | Stiffness (N/mm) | Max U (mm) | Shell max (MPa) | Shell p99.9 (MPa) | Shell SF | Core min SF | Saturated count | Iterations (updates after iter0) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | 0.2797 | 0.0711 | 6279.7 | 1.4232 | 850.7 | 394.4 | 1.037 | 1.317 | 38 | 6 |
| BC | 0.2796 | 0.0709 | 7210.7 | 1.4658 | 711.2 | 388.0 | 1.241 | 1.317 | 38 | 6 |
| C2 | 0.2788 | 0.0702 | 7238.7 | 1.4668 | 695.1 | 387.2 | 1.270 | 1.327 | 38 | 6 |

Iterations count optimization updates after iter0; history tables also include the initial evaluation. Shell SF is the stored SF based on raw shell maximum, not p99.9. Saturated counts elements below target SF 1.65 at the top of their lattice ladder.

## Percent change versus cycle 1 (C1)

| Run vs C1 | Total mass (kg) | Core mass (kg) | Stiffness (N/mm) | Max U (mm) | Shell max (MPa) | Shell p99.9 (MPa) | Shell SF | Core min SF | Saturated count | Iterations (updates after iter0) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 vs C1 | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% |
| BC vs C1 | -0.04% | -0.28% | +14.83% | +2.99% | -16.40% | -1.62% | +19.67% | +0.00% | +0.00% | +0.00% |
| C2 vs C1 | -0.32% | -1.27% | +15.27% | +3.06% | -18.29% | -1.83% | +22.47% | +0.76% | +0.00% | +0.00% |

Percent change = 100 * (run - baseline) / baseline; zero baselines are n/a. Signs describe change, without a pass/fail interpretation.

## Support and design effects

| Effect (% change) | Total mass (kg) | Core mass (kg) | Stiffness (N/mm) | Max U (mm) | Shell max (MPa) | Shell p99.9 (MPa) | Shell SF | Core min SF | Saturated count | Iterations (updates after iter0) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Support effect: BC vs C1 | -0.04% | -0.28% | +14.83% | +2.99% | -16.40% | -1.62% | +19.67% | +0.00% | +0.00% | +0.00% |
| Design effect: C2 vs BC | -0.29% | -0.99% | +0.39% | +0.07% | -2.26% | -0.21% | +2.34% | +0.76% | +0.00% | +0.00% |

The bcall script re-optimizes from uniform GYR_040; its support-effect row includes re-optimization and is not a frozen-final-design BC test. Cycle 2 also changes material calibrations: IWP_040 E/yield strength changes from 24515.6/142.6 to 23430/119.4 MPa, and some density values change. The design effect includes these changes.

SF values are reported numerically only, following `SUMMARY_REPORT_20261125.md`. That report identifies a mesh-sensitive raw shell peak in cycle 1; it does not establish the same peak cause for the new support or cycle 2.

## Final zone counts by lattice type and nominal density

Counts are core elements, not volumes or masses. Density is the material-name suffix (025 = 0.25), not achieved RVE density. A material omitted from an available zone_counts map has count zero.

| Type | Nominal density | Material | C1 | BC | C2 |
| --- | --- | --- | --- | --- | --- |
| GYR | 0.25 | GYR_025 | 60753 | 61209 | 54256 |
| GYR | 0.40 | GYR_040 | 11795 | 11297 | 36 |
| GYR | 0.60 | GYR_060 | 540 | 540 | 0 |
| GYR | 0.80 | GYR_080 | 1174 | 1174 | 612 |
| DIA | 0.25 | DIA_025 | 0 | 0 | 11463 |
| DIA | 0.40 | DIA_040 | 0 | 0 | 2644 |
| DIA | 0.60 | DIA_060 | 0 | 0 | 1435 |
| DIA | 0.80 | DIA_080 | 0 | 0 | 0 |
| SWP | 0.25 | SWP_025 | 0 | 0 | 160 |
| SWP | 0.40 | SWP_040 | 0 | 0 | 2716 |
| SWP | 0.60 | SWP_060 | 0 | 0 | 0 |
| SWP | 0.80 | SWP_080 | 0 | 0 | 0 |
| IWP | 0.25 | IWP_025 | 0 | 0 | 70 |
| IWP | 0.40 | IWP_040 | 1757 | 1799 | 2321 |
| IWP | 0.60 | IWP_060 | 0 | 0 | 306 |
| IWP | 0.80 | IWP_080 | 0 | 0 | 0 |

## Per-iteration histories

### C1: bracket_opt_latticeonly_new

| Iteration | Job | Total mass (kg) | Core mass (kg) | Stiffness (N/mm) | Max U (mm) | Shell max (MPa) | Shell p99.9 (MPa) | Shell SF | Core min SF | Saturated count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | iter0_uniform_gyr040 | 0.3092 | 0.1006 | 6537.9 | 1.4048 | 758.4 | 411.6 | 1.164 | 1.077 | 0 |
| 1 | iter1_graded_opt | 0.2789 | 0.0703 | 6194.7 | 1.4471 | 850.5 | 408.4 | 1.038 | 1.288 | 0 |
| 2 | iter2_graded_opt | 0.2791 | 0.0705 | 6210.5 | 1.4424 | 850.7 | 405.9 | 1.037 | 1.106 | 0 |
| 3 | iter3_graded_opt | 0.2797 | 0.0711 | 6270.1 | 1.4258 | 850.7 | 396.2 | 1.037 | 1.315 | 38 |
| 4 | iter4_graded_opt | 0.2798 | 0.0712 | 6280.2 | 1.4231 | 850.7 | 394.6 | 1.037 | 1.314 | 38 |
| 5 | iter5_graded_opt | 0.2798 | 0.0712 | 6281.5 | 1.4228 | 850.7 | 394.3 | 1.037 | 1.316 | 38 |
| 6 | iter6_graded_opt | 0.2797 | 0.0711 | 6279.7 | 1.4232 | 850.7 | 394.4 | 1.037 | 1.317 | 38 |

| Iteration | GYR_025 | GYR_040 | GYR_060 | GYR_080 | DIA_025 | DIA_040 | DIA_060 | DIA_080 | SWP_025 | SWP_040 | SWP_060 | SWP_080 | IWP_025 | IWP_040 | IWP_060 | IWP_080 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 76019 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1 | 59906 | 12418 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3695 | 0 | 0 |
| 2 | 60369 | 12262 | 1035 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2353 | 0 | 0 |
| 3 | 60525 | 11899 | 441 | 1035 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2119 | 0 | 0 |
| 4 | 60588 | 11873 | 592 | 1144 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1822 | 0 | 0 |
| 5 | 60705 | 11769 | 542 | 1196 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1807 | 0 | 0 |
| 6 | 60753 | 11795 | 540 | 1174 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1757 | 0 | 0 |

### BC: bracket_opt_latticeonly_bcall_new

| Iteration | Job | Total mass (kg) | Core mass (kg) | Stiffness (N/mm) | Max U (mm) | Shell max (MPa) | Shell p99.9 (MPa) | Shell SF | Core min SF | Saturated count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | iter0_uniform_gyr040 | 0.3092 | 0.1006 | 7407.1 | 1.4498 | 632.2 | 409.0 | 1.396 | 1.077 | 0 |
| 1 | iter1_graded_opt | 0.2787 | 0.0701 | 7097.4 | 1.4900 | 711.2 | 405.2 | 1.241 | 1.288 | 0 |
| 2 | iter2_graded_opt | 0.2789 | 0.0703 | 7119.6 | 1.4853 | 711.2 | 400.1 | 1.241 | 1.106 | 0 |
| 3 | iter3_graded_opt | 0.2795 | 0.0709 | 7198.0 | 1.4684 | 711.2 | 390.0 | 1.241 | 1.315 | 38 |
| 4 | iter4_graded_opt | 0.2796 | 0.0710 | 7211.2 | 1.4657 | 711.2 | 388.0 | 1.241 | 1.314 | 38 |
| 5 | iter5_graded_opt | 0.2796 | 0.0710 | 7213.0 | 1.4654 | 711.2 | 387.7 | 1.241 | 1.316 | 38 |
| 6 | iter6_graded_opt | 0.2796 | 0.0709 | 7210.7 | 1.4658 | 711.2 | 388.0 | 1.241 | 1.317 | 38 |

| Iteration | GYR_025 | GYR_040 | GYR_060 | GYR_080 | DIA_025 | DIA_040 | DIA_060 | DIA_080 | SWP_025 | SWP_040 | SWP_060 | SWP_080 | IWP_025 | IWP_040 | IWP_060 | IWP_080 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 76019 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1 | 60388 | 11936 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3695 | 0 | 0 |
| 2 | 60825 | 11761 | 1035 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2398 | 0 | 0 |
| 3 | 60980 | 11402 | 441 | 1035 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2161 | 0 | 0 |
| 4 | 61044 | 11375 | 592 | 1144 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1864 | 0 | 0 |
| 5 | 61161 | 11271 | 542 | 1196 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1849 | 0 | 0 |
| 6 | 61209 | 11297 | 540 | 1174 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1799 | 0 | 0 |

### C2: bracket_opt_cycle2_new

| Iteration | Job | Total mass (kg) | Core mass (kg) | Stiffness (N/mm) | Max U (mm) | Shell max (MPa) | Shell p99.9 (MPa) | Shell SF | Core min SF | Saturated count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | iter0_domain_seed | 0.2832 | 0.0746 | 7275.4 | 1.4637 | 668.5 | 408.2 | 1.320 | 1.230 | 0 |
| 1 | iter1_graded_opt | 0.2787 | 0.0700 | 7185.0 | 1.4795 | 694.9 | 396.7 | 1.270 | 1.330 | 0 |
| 2 | iter2_graded_opt | 0.2787 | 0.0701 | 7212.6 | 1.4728 | 695.1 | 391.5 | 1.270 | 1.324 | 36 |
| 3 | iter3_graded_opt | 0.2788 | 0.0702 | 7230.0 | 1.4687 | 695.1 | 388.1 | 1.270 | 1.327 | 39 |
| 4 | iter4_graded_opt | 0.2788 | 0.0702 | 7239.0 | 1.4668 | 695.1 | 387.2 | 1.270 | 1.326 | 40 |
| 5 | iter5_graded_opt | 0.2788 | 0.0702 | 7239.0 | 1.4667 | 695.1 | 387.4 | 1.270 | 1.327 | 38 |
| 6 | iter6_graded_opt | 0.2788 | 0.0702 | 7238.7 | 1.4668 | 695.1 | 387.2 | 1.270 | 1.327 | 38 |

| Iteration | GYR_025 | GYR_040 | GYR_060 | GYR_080 | DIA_025 | DIA_040 | DIA_060 | DIA_080 | SWP_025 | SWP_040 | SWP_060 | SWP_080 | IWP_025 | IWP_040 | IWP_060 | IWP_080 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 54292 | 0 | 0 | 0 | 0 | 14139 | 0 | 0 | 0 | 4880 | 0 | 0 | 0 | 2708 | 0 | 0 |
| 1 | 54247 | 45 | 0 | 0 | 10794 | 3236 | 1918 | 0 | 101 | 2970 | 0 | 0 | 66 | 2413 | 229 | 0 |
| 2 | 54254 | 38 | 0 | 442 | 11245 | 2845 | 1469 | 0 | 123 | 2901 | 0 | 0 | 67 | 2366 | 269 | 0 |
| 3 | 54257 | 35 | 0 | 496 | 11380 | 2723 | 1501 | 0 | 141 | 2784 | 0 | 0 | 67 | 2337 | 298 | 0 |
| 4 | 54256 | 36 | 0 | 585 | 11440 | 2663 | 1464 | 0 | 147 | 2731 | 0 | 0 | 67 | 2320 | 310 | 0 |
| 5 | 54256 | 34 | 2 | 613 | 11458 | 2647 | 1436 | 0 | 156 | 2720 | 0 | 0 | 68 | 2322 | 307 | 0 |
| 6 | 54256 | 36 | 0 | 612 | 11463 | 2644 | 1435 | 0 | 160 | 2716 | 0 | 0 | 70 | 2321 | 306 | 0 |

## Figures

Figures pending: matplotlib unavailable (ModuleNotFoundError).
