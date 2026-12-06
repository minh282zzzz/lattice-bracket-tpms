# Safety factor report

Paper 0 (Tok & Fedai 2025) reports SF_raw = yield / von Mises,
the raw minimum over the whole part: Ti64 1.32, maraging 1.64; target 1.5.
These paper values are reference results, not results from these ODBs.

Uses the last job in opt_history.json and the last frame of the last step.
Stresses/yields are MPa; centroids are undeformed ODB coordinates in mm.
SHELL_E yield = 882.528; CORE_E yields use labels/zones in the matching job_zones.json.
SF_raw is min(sy/Mises) over every IP. Zero Mises gives infinite SF.
A spike has max IP Mises > 1.5 * max(neighbor element median IP Mises).
Neighbors share any connectivity node, exclude self, and belong to the same set.
Elements without neighbors are retained. Detection is simultaneous, without iteration.
SF_filtered removes all IPs of spike elements; all removed gives N/A.
SF_p999 uses the unfiltered nearest-rank 99.9th Mises percentile within each material,
then takes the minimum sy/percentile across materials. Its location is the selected IP element.
For heterogeneous CORE_E this differs from a pooled Mises percentile.
Ties select the lowest element/IP label. C3D10 centroids average the four corner nodes;
other elements average all connectivity nodes. Filtered/percentile SF are diagnostic.

## D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\bracket_opt_cycle4_new

Job: `iter6_graded_opt`; instance: `BR-1`.

| Set | Metric | SF | Mises (MPa) | Material | sy (MPa) | Element | IP | Centroid x, y, z (mm) | Spikes removed | Elements / IPs |
|---|---|---:|---:|---|---:|---:|---:|---|---:|---|
| SHELL_E | SF_raw | 1.28305 | 687.83417 | TI64 | 882.52800 | 71175 | 1 | 60.6002, -18.9929, 58.0276 | 72 | 109721 / 438884 |
| SHELL_E | SF_filtered | 2.04244 | 432.09402 | TI64 | 882.52800 | 25765 | 2 | 103.6736, -4.9566, 26.0827 | 72 | 109721 / 438884 |
| SHELL_E | SF_p999 | 2.39852 | 367.94617 | TI64 | 882.52800 | 24159 | 4 | 115.9655, -2.9977, 63.4466 | 72 | 109721 / 438884 |
| CORE_E | SF_raw | 1.40119 | 148.87375 | DIA_060 | 208.60000 | 37900 | 1 | 115.0405, 0.1896, 56.9478 | 42 | 76019 / 304076 |
| CORE_E | SF_filtered | 1.40119 | 148.87375 | DIA_060 | 208.60000 | 37900 | 1 | 115.0405, 0.1896, 56.9478 | 42 | 76019 / 304076 |
| CORE_E | SF_p999 | 1.59800 | 130.53809 | DIA_060 | 208.60000 | 118813 | 1 | 114.5891, 2.1512, 52.4116 | 42 | 76019 / 304076 |

Whole-part SF_raw (min of SHELL_E and CORE_E): **1.28305**; target 1.5: **FAIL**.

## D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle6_pbc_aniso\results\bracket_opt_cycle6_pbc_aniso_new

Job: `iter6_graded_opt`; instance: `BR-1`.

| Set | Metric | SF | Mises (MPa) | Material | sy (MPa) | Element | IP | Centroid x, y, z (mm) | Spikes removed | Elements / IPs |
|---|---|---:|---:|---|---:|---:|---:|---|---:|---|
| SHELL_E | SF_raw | 1.27424 | 692.59027 | TI64 | 882.52800 | 71175 | 1 | 60.6002, -18.9929, 58.0276 | 98 | 109721 / 438884 |
| SHELL_E | SF_filtered | 1.95598 | 451.19424 | TI64 | 882.52800 | 23412 | 2 | 116.0167, 4.6253, 64.1808 | 98 | 109721 / 438884 |
| SHELL_E | SF_p999 | 2.30223 | 383.33630 | TI64 | 882.52800 | 55229 | 3 | 103.4033, 5.0212, 62.2074 | 98 | 109721 / 438884 |
| CORE_E | SF_raw | 1.19659 | 79.40084 | SWP_040 | 95.01000 | 166844 | 4 | 104.6716, -2.6456, 66.2150 | 51 | 76019 / 304076 |
| CORE_E | SF_filtered | 1.19659 | 79.40084 | SWP_040 | 95.01000 | 166844 | 4 | 104.6716, -2.6456, 66.2150 | 51 | 76019 / 304076 |
| CORE_E | SF_p999 | 1.25969 | 75.42310 | SWP_040 | 95.01000 | 177060 | 3 | 106.3241, -4.5146, 64.3828 | 51 | 76019 / 304076 |

Whole-part SF_raw (min of SHELL_E and CORE_E): **1.19659**; target 1.5: **FAIL**.

## D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle6b_pbc_skin15\results\bracket_opt_cycle6b_pbc_skin15_new

Job: `iter5_graded_opt`; instance: `BR-1`.

| Set | Metric | SF | Mises (MPa) | Material | sy (MPa) | Element | IP | Centroid x, y, z (mm) | Spikes removed | Elements / IPs |
|---|---|---:|---:|---|---:|---:|---:|---|---:|---|
| SHELL_E | SF_raw | 1.27728 | 690.94403 | TI64 | 882.52800 | 71175 | 1 | 60.6002, -18.9929, 58.0276 | 98 | 109721 / 438884 |
| SHELL_E | SF_filtered | 2.10093 | 420.06564 | TI64 | 882.52800 | 25765 | 2 | 103.6736, -4.9566, 26.0827 | 98 | 109721 / 438884 |
| SHELL_E | SF_p999 | 2.49939 | 353.09735 | TI64 | 882.52800 | 55405 | 3 | 103.5470, 12.6953, 61.8345 | 98 | 109721 / 438884 |
| CORE_E | SF_raw | 1.67033 | 56.88101 | SWP_040 | 95.01000 | 6473 | 2 | 107.0000, -3.0120, 69.0398 | 38 | 76019 / 304076 |
| CORE_E | SF_filtered | 1.67033 | 56.88101 | SWP_040 | 95.01000 | 6473 | 2 | 107.0000, -3.0120, 69.0398 | 38 | 76019 / 304076 |
| CORE_E | SF_p999 | 1.72387 | 55.16644 | GYR_040 | 95.10000 | 139785 | 2 | 54.7032, 7.4846, 50.8085 | 38 | 76019 / 304076 |

Whole-part SF_raw (min of SHELL_E and CORE_E): **1.27728**; target 1.5: **FAIL**.

## Cross-run comparison

| Run | Set | SF_raw | SF_filtered | SF_p999 | Spikes removed |
|---|---|---:|---:|---:|---:|
| D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\bracket_opt_cycle4_new | SHELL_E | 1.28305 | 2.04244 | 2.39852 | 72 |
| D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\bracket_opt_cycle4_new | CORE_E | 1.40119 | 1.40119 | 1.59800 | 42 |
| D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle6_pbc_aniso\results\bracket_opt_cycle6_pbc_aniso_new | SHELL_E | 1.27424 | 1.95598 | 2.30223 | 98 |
| D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle6_pbc_aniso\results\bracket_opt_cycle6_pbc_aniso_new | CORE_E | 1.19659 | 1.19659 | 1.25969 | 51 |
| D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle6b_pbc_skin15\results\bracket_opt_cycle6b_pbc_skin15_new | SHELL_E | 1.27728 | 2.10093 | 2.49939 | 98 |
| D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle6b_pbc_skin15\results\bracket_opt_cycle6b_pbc_skin15_new | CORE_E | 1.67033 | 1.67033 | 1.72387 | 38 |
