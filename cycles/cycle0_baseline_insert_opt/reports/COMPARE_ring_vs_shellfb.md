# Comparison: `bracket_opt_shellfb_new` vs `bracket_opt_shellfb_ring_new`

Final design comparison between shell-feedback optimization (`shellfb_new`) and ring-reinforced shell-feedback optimization (`shellfb_ring_new`).

## Final Design Metrics

| Metric | `shellfb_new` (iter4_graded_opt) | `shellfb_ring_new` (iter4_graded_opt) | Delta (`ring - shellfb`) |
|---|---:|---:|---:|
| Total mass (kg) | 0.2840 | 0.2840 | +0.0000 (+0.0%) |
| Core mass (kg) | 0.0754 | 0.0754 | +0.0000 (+0.0%) |
| Stiffness (N/mm) | 6650.7 | 6650.7 | +0.0 (+0.0%) |
| Max U (mm) | 1.3286 | 1.3286 | +0.0000 (+0.0%) |
| Shell max vM (MPa) | 849.5 | 849.5 | +0.0 (+0.0%) |
| Shell p99.9 vM (MPa) | 364.2 | 364.2 | +0.0 (+0.0%) |
| Shell SF | 1.039 | 1.039 | +0.000 (+0.0%) |
| Core min SF | 1.753 | 1.753 | +0.000 (+0.0%) |
| Zone vol `TI64` (mm^3) | 1679.1 | 1679.1 | +0.0 (+0.0%) |
| Zone vol `IWP_040` (mm^3) | 4003.5 | 4003.5 | +0.0 (+0.0%) |
| Zone vol `GYR_040` (mm^3) | 6285.8 | 6285.8 | +0.0 (+0.0%) |
| Zone vol `GYR_025` (mm^3) | 44788.2 | 44788.2 | +0.0 (+0.0%) |
| `shell_hot_count` per iter | iter0_uniform_gyr040: 1; iter1_graded_opt: 1; iter2_graded_opt: 1; iter3_graded_opt: 1; iter4_graded_opt: 1 | iter0_uniform_gyr040: 1; iter1_graded_opt: 1; iter2_graded_opt: 1; iter3_graded_opt: 1; iter4_graded_opt: 1 | - |

## `shell_hot_count` Iteration History (`shellfb_ring_new`)

| Iter | Job | `shell_hot_count` | Shell max vM (MPa) | Shell p99.9 (MPa) | Shell SF | Core min SF | Total mass (kg) |
|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | `iter0_uniform_gyr040` | 1 | 758.4 | 411.6 | 1.164 | 1.077 | 0.3092 |
| 1 | `iter1_graded_opt` | 1 | 849.2 | 365.2 | 1.039 | 1.549 | 0.2842 |
| 2 | `iter2_graded_opt` | 1 | 849.5 | 364.1 | 1.039 | 1.753 | 0.2841 |
| 3 | `iter3_graded_opt` | 1 | 849.5 | 364.2 | 1.039 | 1.753 | 0.2840 |
| 4 | `iter4_graded_opt` | 1 | 849.5 | 364.2 | 1.039 | 1.753 | 0.2840 |

## Final Zone Bounding Boxes (`final_zone_summary.json`)

| Zone | `shellfb_new` elems / bbox (x; y; z mm) | `shellfb_ring_new` elems / bbox (x; y; z mm) |
|---|---|---|
| `TI64` | 3756 elems; x=[100.7, 117.7], y=[-12.7, 13.0], z=[25.6, 73.5] | 3756 elems; x=[100.7, 117.7], y=[-12.7, 13.0], z=[25.6, 73.5] |
| `IWP_040` | 6733 elems; x=[97.2, 118.4], y=[-16.5, 16.8], z=[23.4, 77.2] | 6733 elems; x=[97.2, 118.4], y=[-16.5, 16.8], z=[23.4, 77.2] |
| `GYR_040` | 7492 elems; x=[37.5, 121.7], y=[-17.0, 17.0], z=[14.1, 82.8] | 7492 elems; x=[37.5, 121.7], y=[-17.0, 17.0], z=[14.1, 82.8] |
| `GYR_025` | 58038 elems; x=[2.0, 123.0], y=[-17.0, 17.0], z=[2.1, 83.0] | 58038 elems; x=[2.0, 123.0], y=[-17.0, 17.0], z=[2.1, 83.0] |

![Comparison bar chart](compare_ring.png)
