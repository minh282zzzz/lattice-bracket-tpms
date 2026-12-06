# Results dashboard

Snapshot: 2026-11-25T17:52:28.856211

JSON snapshot only; no solver or ODB access. Missing/unreadable data = pending.
Final summary record is preferred; final history record is shown separately below.
GB means 1,000,000,000 bytes.

## Optimization final results

| Run | Status | Job | Total kg | Core kg | Stiffness N/mm | Max U mm | Shell max vM MPa | Shell p99.9 MPa | Shell SF | Core min SF |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bracket_opt_sy_new | available | iter2_graded_opt | 0.2841 | 0.0755 | 6651.6 | 1.3284 | 849.5 | 364.1 | 1.039 | 1.753 |
| bracket_opt_shellfb_new | available | iter4_graded_opt | 0.284 | 0.0754 | 6650.7 | 1.3286 | 849.5 | 364.2 | 1.039 | 1.753 |
| bracket_opt_shellfb_ring_new | available | iter4_graded_opt | 0.284 | 0.0754 | 6650.7 | 1.3286 | 849.5 | 364.2 | 1.039 | 1.753 |
| bracket_opt_latticeonly_new | available | iter6_graded_opt | 0.2797 | 0.0711 | 6279.7 | 1.4232 | 850.7 | 394.4 | 1.037 | 1.317 |
| bracket_opt_latticeonly_aniso_new | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending |

## Final history records

| Run | Last history job | total_mass_kg | core_mass_kg | stiffness_N_per_mm | max_U_mm | shell_max_MPa | shell_p999_MPa | shell_SF | core_min_SF |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bracket_opt_sy_new | iter2_graded_opt | 0.2841 | 0.0755 | 6651.6 | 1.3284 | 849.5 | 364.1 | 1.039 | 1.753 |
| bracket_opt_shellfb_new | iter4_graded_opt | 0.284 | 0.0754 | 6650.7 | 1.3286 | 849.5 | 364.2 | 1.039 | 1.753 |
| bracket_opt_shellfb_ring_new | iter4_graded_opt | 0.284 | 0.0754 | 6650.7 | 1.3286 | 849.5 | 364.2 | 1.039 | 1.753 |
| bracket_opt_latticeonly_new | iter6_graded_opt | 0.2797 | 0.0711 | 6279.7 | 1.4232 | 850.7 | 394.4 | 1.037 | 1.317 |
| bracket_opt_latticeonly_aniso_new | pending | pending | pending | pending | pending | pending | pending | pending | pending |

## Zone element counts

| Run | Zone | Final record elems | Summary bbox count |
| --- | --- | --- | --- |
| bracket_opt_sy_new | GYR_025 | 57967 | 57967 |
| bracket_opt_sy_new | GYR_040 | 7563 | 7563 |
| bracket_opt_sy_new | IWP_040 | 6733 | 6733 |
| bracket_opt_sy_new | TI64 | 3756 | 3756 |
| bracket_opt_shellfb_new | GYR_025 | 58038 | 58038 |
| bracket_opt_shellfb_new | GYR_040 | 7492 | 7492 |
| bracket_opt_shellfb_new | IWP_040 | 6733 | 6733 |
| bracket_opt_shellfb_new | TI64 | 3756 | 3756 |
| bracket_opt_shellfb_ring_new | GYR_025 | 58038 | 58038 |
| bracket_opt_shellfb_ring_new | GYR_040 | 7492 | 7492 |
| bracket_opt_shellfb_ring_new | IWP_040 | 6733 | 6733 |
| bracket_opt_shellfb_ring_new | TI64 | 3756 | 3756 |
| bracket_opt_latticeonly_new | GYR_025 | 60753 | 60753 |
| bracket_opt_latticeonly_new | GYR_040 | 11795 | 11795 |
| bracket_opt_latticeonly_new | GYR_060 | 540 | 540 |
| bracket_opt_latticeonly_new | GYR_080 | 1174 | 1174 |
| bracket_opt_latticeonly_new | IWP_040 | 1757 | 1757 |
| bracket_opt_latticeonly_aniso_new | pending | pending | pending |

## Saturation per iteration (when recorded)

| Run | Iteration/job | saturated |
| --- | --- | --- |
| bracket_opt_sy_new | pending | pending |
| bracket_opt_shellfb_new | pending | pending |
| bracket_opt_shellfb_ring_new | pending | pending |
| bracket_opt_latticeonly_new | iter0_uniform_gyr040 | 0 |
| bracket_opt_latticeonly_new | iter1_graded_opt | 0 |
| bracket_opt_latticeonly_new | iter2_graded_opt | 0 |
| bracket_opt_latticeonly_new | iter3_graded_opt | 38 |
| bracket_opt_latticeonly_new | iter4_graded_opt | 38 |
| bracket_opt_latticeonly_new | iter5_graded_opt | 38 |
| bracket_opt_latticeonly_new | iter6_graded_opt | 38 |
| bracket_opt_latticeonly_aniso_new | pending | pending |

## RVE z compression (eps_y descending)

| Rank | Name | rho | eps_y | E_star MPa | sigma_y_max MPa |
| --- | --- | --- | --- | --- | --- |
| 1 | rve_schwarzp_025 | 0.25 | 0.008695 | 6314 | 54.9 |
| 2 | rve_gyroid_025 | 0.2569 | 0.006605 | 8691 | 57.4 |
| 3 | rve_schwarzp_040 | 0.3856 | 0.006449 | 14730 | 95.01 |
| 4 | rve_splitp_025 | 0.2493 | 0.006446 | 9032 | 58.22 |
| 5 | rve_iwp_025 | 0.2471 | 0.006194 | 10550 | 65.34 |
| 6 | rve_diamond_040 | 0.403 | 0.005781 | 22170 | 128.1 |
| 7 | rve_diamond_025 | 0.2646 | 0.005746 | 13110 | 75.33 |
| 8 | rve_splitp_040 | 0.4001 | 0.00545 | 20650 | 112.6 |
| 9 | rve_gyroid_041 | 0.4059 | 0.005255 | 18100 | 95.14 |
| 10 | rve_iwp_040 | 0.4023 | 0.005094 | 23430 | 119.4 |
| 11 | rve_diamond_060 | 0.5998 | 0.005083 | 41040 | 208.6 |
| 12 | rve_splitp_060 | 0.5991 | 0.00484 | 41100 | 198.9 |
| 13 | rve_iwp_060 | 0.5969 | 0.00469 | 44470 | 208.6 |
| 14 | rve_gyroid_060 | 0.5979 | 0.00445 | 35780 | 159.2 |
| 15 | rve_gyroid_080 | 0.796 | 0.004191 | 66140 | 277.2 |

## RVE shear

| Name | rho | G_star MPa |
| --- | --- | --- |
| rve_diamond_040_shear | 0.403 | 3061 |
| rve_gyroid_040_shear | 0.3972 | 2634 |
| rve_schwarzp_040_shear | 0.3856 | 2347 |
| rve_splitp_040_shear | 0.4001 | 2847 |

## Fusion mesh seeds

| Seed folder | Status | seed mm | Elements | Max U mm | Shell max MPa | Shell p99.9 MPa | Core max MPa |
| --- | --- | --- | --- | --- | --- | --- | --- |
| seed_1.25 | pending | pending | pending | pending | pending | pending | pending |
| seed_1.6 | available | 1.6 | 189404 | 1.40442 | 1072.02 | 411.964 | 89.8263 |

Source: `C:/Users/ASUS/Desktop/Bracket_A_TopOpt_Ti64/03_abaqus/fusion_match/seed_*/bracket_fusion_match_results.json`

## Disk usage

| Drive | Free GB |
| --- | --- |
| C:/ | 77.1425 |
| D:/ | 97.5904 |


| Run folder | Size GB (logical file sizes) |
| --- | --- |
| bracket_opt_sy_new | 0.5090 |
| bracket_opt_shellfb_new | 0.3568 |
| bracket_opt_shellfb_ring_new | 0.8403 |
| bracket_opt_latticeonly_new | 1.1717 |
| bracket_opt_latticeonly_aniso_new | 0.0006 |
| rve_sweep | 1.1215 |
| C:/Users/ASUS/Desktop/Bracket_A_TopOpt_Ti64/03_abaqus/fusion_match/seed_1.25 | 0.0006 |
| C:/Users/ASUS/Desktop/Bracket_A_TopOpt_Ti64/03_abaqus/fusion_match/seed_1.6 | 0.1647 |

## Related reports
- [HOTSPOTS_shellfb.md](HOTSPOTS_shellfb.md)
- PRINCIPAL_DIRS.md: pending

Plot pending: No module named 'matplotlib'

## Pending input details

- D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\bracket_opt_latticeonly_aniso_new\opt_history.json: pending ([Errno 2] No such file or directory: 'D:\\Topology_DfAM_Work_2026-10-14\\LatticeOpt_20261125\\bracket_opt_latticeonly_aniso_new\\opt_history.json')
- D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\bracket_opt_latticeonly_aniso_new\final_zone_summary.json: pending ([Errno 2] No such file or directory: 'D:\\Topology_DfAM_Work_2026-10-14\\LatticeOpt_20261125\\bracket_opt_latticeonly_aniso_new\\final_zone_summary.json')
- C:/Users/ASUS/Desktop/Bracket_A_TopOpt_Ti64/03_abaqus/fusion_match\seed_1.25\bracket_fusion_match_results.json: pending ([Errno 2] No such file or directory: 'C:/Users/ASUS/Desktop/Bracket_A_TopOpt_Ti64/03_abaqus/fusion_match\\seed_1.25\\bracket_fusion_match_results.json')
