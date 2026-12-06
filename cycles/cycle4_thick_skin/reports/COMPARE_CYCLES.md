# Optimizer cycle comparison

Source: opt_history.json only. Final means the last saved record, not confirmation that an optimizer has finished. Missing runs/fields are pending. No solver, ODB, or INP access is used.

| ID | Run folder | Status |
| --- | --- | --- |
| R1 | bracket_opt_latticeonly_new | available (7 saved evaluations) |
| R2 | bracket_opt_latticeonly_bcall_new | available (7 saved evaluations) |
| R3 | bracket_opt_cycle2_new | available (7 saved evaluations) |
| R4 | bracket_opt_cycle3_new | available (7 saved evaluations) |

## Final metrics

| Run | Total mass (kg) | Core mass (kg) | Stiffness (N/mm) | Max U (mm) | Shell max (MPa) | Shell p99.9 (MPa) | Shell SF (stored) | Core min SF | Saturated count | Iterations after iter0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | 0.2797 | 0.0711 | 6279.7 | 1.4232 | 850.7 | 394.4 | 1.037 | 1.317 | 38 | 6 |
| R2 | 0.2796 | 0.0709 | 7210.7 | 1.4658 | 711.2 | 388.0 | 1.241 | 1.317 | 38 | 6 |
| R3 | 0.2788 | 0.0702 | 7238.7 | 1.4668 | 695.1 | 387.2 | 1.270 | 1.327 | 38 | 6 |
| R4 | 0.2760 | 0.0674 | 7170.8 | 1.4856 | 688.4 | 403.9 | 1.282 | 1.267 | 37 | 6 |

Iterations = saved evaluations minus one (updates after iter0). Shell SF is the stored raw-maximum-based SF. Saturated is the stored count of core elements below target SF at their top lattice rung.

## Percent change versus first run (R1)

| Run vs R1 | Total mass (kg) | Core mass (kg) | Stiffness (N/mm) | Max U (mm) | Shell max (MPa) | Shell p99.9 (MPa) | Shell SF (stored) | Core min SF | Saturated count | Iterations after iter0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% |
| R2 | -0.04% | -0.28% | +14.83% | +2.99% | -16.40% | -1.62% | +19.67% | +0.00% | +0.00% | +0.00% |
| R3 | -0.32% | -1.27% | +15.27% | +3.06% | -18.29% | -1.83% | +22.47% | +0.76% | +0.00% | +0.00% |
| R4 | -1.32% | -5.20% | +14.19% | +4.38% | -19.08% | +2.41% | +23.63% | -3.80% | -2.63% | +0.00% |

Change = 100 * (run - first run) / first run. Zero baselines are n/a; a missing first run stays pending, with no replacement baseline.

## Efficiency (ranked by stiffness per total mass, descending)

All denominators are final total mass in kg (shell plus core). K/m = stiffness_N_per_mm / total_mass_kg; core SF/m = core_min_SF / m; shell p99.9 SF = 882.528 MPa / shell_p999_MPa; shell p99.9 SF/m = (882.528 / shell_p999_MPa) / m. Missing/nonpositive denominators are pending. Unrankable runs appear last.

Inspired by Paper 2 in PAPER_NOTES_MDPI_2026.md, specific failure load SFL = failure load / specimen mass (N/g). SF/kg is a comparative load-factor proxy under comparable linear loading, not a measured failure load or a verified strength criterion. The paper concerns FDM PLA; its numerical results are not transferred to Ti64.

| Rank | Run | Total mass (kg) | Shell p99.9 SF | Stiffness / mass (N/mm/kg) | Core min SF / mass (1/kg) | Shell p99.9 SF / mass (1/kg) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | R4 | 0.2760 | 2.185 | 25981.2 | 4.591 | 7.917 |
| 2 | R3 | 0.2788 | 2.279 | 25963.8 | 4.760 | 8.175 |
| 3 | R2 | 0.2796 | 2.275 | 25789.3 | 4.710 | 8.135 |
| 4 | R1 | 0.2797 | 2.238 | 22451.6 | 4.709 | 8.000 |

### Efficiency percent change versus R1

| Run vs R1 | Stiffness / mass (N/mm/kg) | Core min SF / mass (1/kg) | Shell p99.9 SF / mass (1/kg) |
| --- | --- | --- | --- |
| R1 | +0.00% | +0.00% | +0.00% |
| R2 | +14.87% | +0.04% | +1.69% |
| R3 | +15.64% | +1.08% | +2.19% |
| R4 | +15.72% | -2.51% | -1.04% |

Runs can differ in supports, calibration, or design domains. These comparisons do not isolate the cause of a change.

## Final zone counts grouped by lattice family and density

Counts are core elements, not mass or volume. Nominal density is the material suffix (025 = 0.25), not achieved RVE density. Omitted materials in an available zone_counts map count as zero; a missing map stays pending.

| Family total | R1 | R2 | R3 | R4 |
| --- | --- | --- | --- | --- |
| GYR | 74262 | 74220 | 54904 | 612 |
| DIA | 0 | 0 | 15542 | 11591 |
| SWP | 0 | 0 | 2876 | 2687 |
| IWP | 1757 | 1799 | 2697 | 61129 |

| Family | Nominal density | Material | R1 | R2 | R3 | R4 |
| --- | --- | --- | --- | --- | --- | --- |
| GYR | 0.25 | GYR_025 | 60753 | 61209 | 54256 | 453 |
| GYR | 0.40 | GYR_040 | 11795 | 11297 | 36 | 32 |
| GYR | 0.60 | GYR_060 | 540 | 540 | 0 | 0 |
| GYR | 0.80 | GYR_080 | 1174 | 1174 | 612 | 127 |
| DIA | 0.25 | DIA_025 | 0 | 0 | 11463 | 7718 |
| DIA | 0.40 | DIA_040 | 0 | 0 | 2644 | 2531 |
| DIA | 0.60 | DIA_060 | 0 | 0 | 1435 | 1342 |
| DIA | 0.80 | DIA_080 | 0 | 0 | 0 | 0 |
| SWP | 0.25 | SWP_025 | 0 | 0 | 160 | 27 |
| SWP | 0.40 | SWP_040 | 0 | 0 | 2716 | 2660 |
| SWP | 0.60 | SWP_060 | 0 | 0 | 0 | 0 |
| SWP | 0.80 | SWP_080 | 0 | 0 | 0 | 0 |
| IWP | 0.25 | IWP_025 | 0 | 0 | 70 | 58585 |
| IWP | 0.40 | IWP_040 | 1757 | 1799 | 2321 | 2267 |
| IWP | 0.60 | IWP_060 | 0 | 0 | 306 | 277 |
| IWP | 0.80 | IWP_080 | 0 | 0 | 0 | 0 |

## Per-iteration history

### R1: bracket_opt_latticeonly_new

| Iteration | Job | Total mass (kg) | Core mass (kg) | Stiffness (N/mm) | Max U (mm) | Shell max (MPa) | Shell p99.9 (MPa) | Shell SF (stored) | Core min SF | Saturated count | Stiffness / mass (N/mm/kg) | Core min SF / mass (1/kg) | Shell p99.9 SF / mass (1/kg) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | iter0_uniform_gyr040 | 0.3092 | 0.1006 | 6537.9 | 1.4048 | 758.4 | 411.6 | 1.164 | 1.077 | 0 | 21144.6 | 3.483 | 6.934 |
| 1 | iter1_graded_opt | 0.2789 | 0.0703 | 6194.7 | 1.4471 | 850.5 | 408.4 | 1.038 | 1.288 | 0 | 22211.2 | 4.618 | 7.748 |
| 2 | iter2_graded_opt | 0.2791 | 0.0705 | 6210.5 | 1.4424 | 850.7 | 405.9 | 1.037 | 1.106 | 0 | 22251.9 | 3.963 | 7.790 |
| 3 | iter3_graded_opt | 0.2797 | 0.0711 | 6270.1 | 1.4258 | 850.7 | 396.2 | 1.037 | 1.315 | 38 | 22417.2 | 4.701 | 7.964 |
| 4 | iter4_graded_opt | 0.2798 | 0.0712 | 6280.2 | 1.4231 | 850.7 | 394.6 | 1.037 | 1.314 | 38 | 22445.3 | 4.696 | 7.993 |
| 5 | iter5_graded_opt | 0.2798 | 0.0712 | 6281.5 | 1.4228 | 850.7 | 394.3 | 1.037 | 1.316 | 38 | 22450.0 | 4.703 | 7.999 |
| 6 | iter6_graded_opt | 0.2797 | 0.0711 | 6279.7 | 1.4232 | 850.7 | 394.4 | 1.037 | 1.317 | 38 | 22451.6 | 4.709 | 8.000 |

| Iteration | GYR_025 | GYR_040 | GYR_060 | GYR_080 | DIA_025 | DIA_040 | DIA_060 | DIA_080 | SWP_025 | SWP_040 | SWP_060 | SWP_080 | IWP_025 | IWP_040 | IWP_060 | IWP_080 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 76019 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1 | 59906 | 12418 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3695 | 0 | 0 |
| 2 | 60369 | 12262 | 1035 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2353 | 0 | 0 |
| 3 | 60525 | 11899 | 441 | 1035 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2119 | 0 | 0 |
| 4 | 60588 | 11873 | 592 | 1144 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1822 | 0 | 0 |
| 5 | 60705 | 11769 | 542 | 1196 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1807 | 0 | 0 |
| 6 | 60753 | 11795 | 540 | 1174 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1757 | 0 | 0 |

### R2: bracket_opt_latticeonly_bcall_new

| Iteration | Job | Total mass (kg) | Core mass (kg) | Stiffness (N/mm) | Max U (mm) | Shell max (MPa) | Shell p99.9 (MPa) | Shell SF (stored) | Core min SF | Saturated count | Stiffness / mass (N/mm/kg) | Core min SF / mass (1/kg) | Shell p99.9 SF / mass (1/kg) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | iter0_uniform_gyr040 | 0.3092 | 0.1006 | 7407.1 | 1.4498 | 632.2 | 409.0 | 1.396 | 1.077 | 0 | 23955.7 | 3.483 | 6.979 |
| 1 | iter1_graded_opt | 0.2787 | 0.0701 | 7097.4 | 1.4900 | 711.2 | 405.2 | 1.241 | 1.288 | 0 | 25466.1 | 4.621 | 7.815 |
| 2 | iter2_graded_opt | 0.2789 | 0.0703 | 7119.6 | 1.4853 | 711.2 | 400.1 | 1.241 | 1.106 | 0 | 25527.4 | 3.966 | 7.909 |
| 3 | iter3_graded_opt | 0.2795 | 0.0709 | 7198.0 | 1.4684 | 711.2 | 390.0 | 1.241 | 1.315 | 38 | 25753.1 | 4.705 | 8.096 |
| 4 | iter4_graded_opt | 0.2796 | 0.0710 | 7211.2 | 1.4657 | 711.2 | 388.0 | 1.241 | 1.314 | 38 | 25791.1 | 4.700 | 8.135 |
| 5 | iter5_graded_opt | 0.2796 | 0.0710 | 7213.0 | 1.4654 | 711.2 | 387.7 | 1.241 | 1.316 | 38 | 25797.6 | 4.707 | 8.141 |
| 6 | iter6_graded_opt | 0.2796 | 0.0709 | 7210.7 | 1.4658 | 711.2 | 388.0 | 1.241 | 1.317 | 38 | 25789.3 | 4.710 | 8.135 |

| Iteration | GYR_025 | GYR_040 | GYR_060 | GYR_080 | DIA_025 | DIA_040 | DIA_060 | DIA_080 | SWP_025 | SWP_040 | SWP_060 | SWP_080 | IWP_025 | IWP_040 | IWP_060 | IWP_080 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 76019 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1 | 60388 | 11936 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3695 | 0 | 0 |
| 2 | 60825 | 11761 | 1035 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2398 | 0 | 0 |
| 3 | 60980 | 11402 | 441 | 1035 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2161 | 0 | 0 |
| 4 | 61044 | 11375 | 592 | 1144 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1864 | 0 | 0 |
| 5 | 61161 | 11271 | 542 | 1196 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1849 | 0 | 0 |
| 6 | 61209 | 11297 | 540 | 1174 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1799 | 0 | 0 |

### R3: bracket_opt_cycle2_new

| Iteration | Job | Total mass (kg) | Core mass (kg) | Stiffness (N/mm) | Max U (mm) | Shell max (MPa) | Shell p99.9 (MPa) | Shell SF (stored) | Core min SF | Saturated count | Stiffness / mass (N/mm/kg) | Core min SF / mass (1/kg) | Shell p99.9 SF / mass (1/kg) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | iter0_domain_seed | 0.2832 | 0.0746 | 7275.4 | 1.4637 | 668.5 | 408.2 | 1.320 | 1.230 | 0 | 25690.0 | 4.343 | 7.634 |
| 1 | iter1_graded_opt | 0.2787 | 0.0700 | 7185.0 | 1.4795 | 694.9 | 396.7 | 1.270 | 1.330 | 0 | 25780.4 | 4.772 | 7.982 |
| 2 | iter2_graded_opt | 0.2787 | 0.0701 | 7212.6 | 1.4728 | 695.1 | 391.5 | 1.270 | 1.324 | 36 | 25879.4 | 4.751 | 8.088 |
| 3 | iter3_graded_opt | 0.2788 | 0.0702 | 7230.0 | 1.4687 | 695.1 | 388.1 | 1.270 | 1.327 | 39 | 25932.6 | 4.760 | 8.156 |
| 4 | iter4_graded_opt | 0.2788 | 0.0702 | 7239.0 | 1.4668 | 695.1 | 387.2 | 1.270 | 1.326 | 40 | 25964.8 | 4.756 | 8.175 |
| 5 | iter5_graded_opt | 0.2788 | 0.0702 | 7239.0 | 1.4667 | 695.1 | 387.4 | 1.270 | 1.327 | 38 | 25964.8 | 4.760 | 8.171 |
| 6 | iter6_graded_opt | 0.2788 | 0.0702 | 7238.7 | 1.4668 | 695.1 | 387.2 | 1.270 | 1.327 | 38 | 25963.8 | 4.760 | 8.175 |

| Iteration | GYR_025 | GYR_040 | GYR_060 | GYR_080 | DIA_025 | DIA_040 | DIA_060 | DIA_080 | SWP_025 | SWP_040 | SWP_060 | SWP_080 | IWP_025 | IWP_040 | IWP_060 | IWP_080 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 54292 | 0 | 0 | 0 | 0 | 14139 | 0 | 0 | 0 | 4880 | 0 | 0 | 0 | 2708 | 0 | 0 |
| 1 | 54247 | 45 | 0 | 0 | 10794 | 3236 | 1918 | 0 | 101 | 2970 | 0 | 0 | 66 | 2413 | 229 | 0 |
| 2 | 54254 | 38 | 0 | 442 | 11245 | 2845 | 1469 | 0 | 123 | 2901 | 0 | 0 | 67 | 2366 | 269 | 0 |
| 3 | 54257 | 35 | 0 | 496 | 11380 | 2723 | 1501 | 0 | 141 | 2784 | 0 | 0 | 67 | 2337 | 298 | 0 |
| 4 | 54256 | 36 | 0 | 585 | 11440 | 2663 | 1464 | 0 | 147 | 2731 | 0 | 0 | 67 | 2320 | 310 | 0 |
| 5 | 54256 | 34 | 2 | 613 | 11458 | 2647 | 1436 | 0 | 156 | 2720 | 0 | 0 | 68 | 2322 | 307 | 0 |
| 6 | 54256 | 36 | 0 | 612 | 11463 | 2644 | 1435 | 0 | 160 | 2716 | 0 | 0 | 70 | 2321 | 306 | 0 |

### R4: bracket_opt_cycle3_new

| Iteration | Job | Total mass (kg) | Core mass (kg) | Stiffness (N/mm) | Max U (mm) | Shell max (MPa) | Shell p99.9 (MPa) | Shell SF (stored) | Core min SF | Saturated count | Stiffness / mass (N/mm/kg) | Core min SF / mass (1/kg) | Shell p99.9 SF / mass (1/kg) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | iter0_cycle2_final | 0.2788 | 0.0702 | 7238.7 | 1.4668 | 695.1 | 387.2 | 1.270 | 1.327 | 38 | 25963.8 | 4.760 | 8.175 |
| 1 | iter1_graded_opt | 0.2764 | 0.0678 | 7201.2 | 1.4787 | 687.9 | 402.8 | 1.283 | 1.182 | 39 | 26053.5 | 4.276 | 7.927 |
| 2 | iter2_graded_opt | 0.2762 | 0.0676 | 7185.7 | 1.4822 | 688.3 | 403.6 | 1.282 | 1.057 | 52 | 26016.3 | 3.827 | 7.917 |
| 3 | iter3_graded_opt | 0.2761 | 0.0675 | 7178.7 | 1.4838 | 688.3 | 403.7 | 1.282 | 1.265 | 42 | 26000.4 | 4.582 | 7.918 |
| 4 | iter4_graded_opt | 0.2761 | 0.0675 | 7175.1 | 1.4846 | 688.4 | 403.9 | 1.282 | 1.265 | 39 | 25987.3 | 4.582 | 7.914 |
| 5 | iter5_graded_opt | 0.2760 | 0.0674 | 7173.2 | 1.4851 | 688.4 | 403.6 | 1.282 | 1.267 | 36 | 25989.9 | 4.591 | 7.923 |
| 6 | iter6_graded_opt | 0.2760 | 0.0674 | 7170.8 | 1.4856 | 688.4 | 403.9 | 1.282 | 1.267 | 37 | 25981.2 | 4.591 | 7.917 |

| Iteration | GYR_025 | GYR_040 | GYR_060 | GYR_080 | DIA_025 | DIA_040 | DIA_060 | DIA_080 | SWP_025 | SWP_040 | SWP_060 | SWP_080 | IWP_025 | IWP_040 | IWP_060 | IWP_080 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 54256 | 36 | 0 | 612 | 11463 | 2644 | 1435 | 0 | 160 | 2716 | 0 | 0 | 70 | 2321 | 306 | 0 |
| 1 | 753 | 34 | 0 | 189 | 8219 | 2643 | 1468 | 0 | 93 | 2720 | 0 | 0 | 57273 | 2321 | 306 | 0 |
| 2 | 494 | 33 | 0 | 144 | 7842 | 2554 | 1397 | 0 | 39 | 2702 | 0 | 0 | 58209 | 2309 | 296 | 0 |
| 3 | 465 | 32 | 0 | 127 | 7751 | 2539 | 1370 | 0 | 23 | 2693 | 0 | 0 | 58424 | 2302 | 293 | 0 |
| 4 | 459 | 32 | 0 | 127 | 7730 | 2533 | 1351 | 0 | 24 | 2677 | 0 | 0 | 58506 | 2297 | 283 | 0 |
| 5 | 456 | 32 | 0 | 127 | 7722 | 2531 | 1344 | 0 | 21 | 2669 | 0 | 0 | 58548 | 2290 | 279 | 0 |
| 6 | 453 | 32 | 0 | 127 | 7718 | 2531 | 1342 | 0 | 27 | 2660 | 0 | 0 | 58585 | 2267 | 277 | 0 |

## Figures

Figures pending: matplotlib unavailable (ModuleNotFoundError).
