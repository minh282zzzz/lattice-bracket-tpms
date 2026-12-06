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

## D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\bracket_opt_cycle2_new

Job: `iter6_graded_opt`; instance: `BR-1`.

| Set | Metric | SF | Mises (MPa) | Material | sy (MPa) | Element | IP | Centroid x, y, z (mm) | Spikes removed | Elements / IPs |
|---|---|---:|---:|---|---:|---:|---:|---|---:|---|
| SHELL_E | SF_raw | 1.26962 | 695.10919 | TI64 | 882.52800 | 71175 | 1 | 60.6002, -18.9929, 58.0276 | 97 | 109721 / 438884 |
| SHELL_E | SF_filtered | 1.88107 | 469.16357 | TI64 | 882.52800 | 25765 | 2 | 103.6736, -4.9566, 26.0827 | 97 | 109721 / 438884 |
| SHELL_E | SF_p999 | 2.27899 | 387.24454 | TI64 | 882.52800 | 43409 | 4 | 116.8052, 2.6250, 59.4091 | 97 | 109721 / 438884 |
| CORE_E | SF_raw | 1.32693 | 208.90285 | GYR_080 | 277.20000 | 125821 | 4 | 115.6452, 2.5013, 55.8800 | 59 | 76019 / 304076 |
| CORE_E | SF_filtered | 1.32693 | 208.90285 | GYR_080 | 277.20000 | 125821 | 4 | 115.6452, 2.5013, 55.8800 | 59 | 76019 / 304076 |
| CORE_E | SF_p999 | 1.34372 | 206.29341 | GYR_080 | 277.20000 | 44052 | 1 | 116.0090, -2.1432, 53.4202 | 59 | 76019 / 304076 |

Whole-part SF_raw (min of SHELL_E and CORE_E): **1.26962**; target 1.5: **FAIL**.

## D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\bracket_opt_cycle3_new

Job: `iter6_graded_opt`; instance: `BR-1`.

| Set | Metric | SF | Mises (MPa) | Material | sy (MPa) | Element | IP | Centroid x, y, z (mm) | Spikes removed | Elements / IPs |
|---|---|---:|---:|---|---:|---:|---:|---|---:|---|
| SHELL_E | SF_raw | 1.28204 | 688.37555 | TI64 | 882.52800 | 71175 | 1 | 60.6002, -18.9929, 58.0276 | 72 | 109721 / 438884 |
| SHELL_E | SF_filtered | 1.87463 | 470.77344 | TI64 | 882.52800 | 23412 | 2 | 116.0167, 4.6253, 64.1808 | 72 | 109721 / 438884 |
| SHELL_E | SF_p999 | 2.18488 | 403.92447 | TI64 | 882.52800 | 44059 | 2 | 116.3797, 4.0675, 58.1393 | 72 | 109721 / 438884 |
| CORE_E | SF_raw | 1.26711 | 164.62692 | DIA_060 | 208.60000 | 44052 | 1 | 116.0090, -2.1432, 53.4202 | 48 | 76019 / 304076 |
| CORE_E | SF_filtered | 1.26711 | 164.62692 | DIA_060 | 208.60000 | 44052 | 1 | 116.0090, -2.1432, 53.4202 | 48 | 76019 / 304076 |
| CORE_E | SF_p999 | 1.35708 | 153.71182 | DIA_060 | 208.60000 | 157459 | 4 | 115.7419, 1.4664, 54.9741 | 48 | 76019 / 304076 |

Whole-part SF_raw (min of SHELL_E and CORE_E): **1.26711**; target 1.5: **FAIL**.

## Cross-run comparison

| Run | Set | SF_raw | SF_filtered | SF_p999 | Spikes removed |
|---|---|---:|---:|---:|---:|
| bracket_opt_cycle2_new | SHELL_E | 1.26962 | 1.88107 | 2.27899 | 97 |
| bracket_opt_cycle2_new | CORE_E | 1.32693 | 1.32693 | 1.34372 | 59 |
| bracket_opt_cycle3_new | SHELL_E | 1.28204 | 1.87463 | 2.18488 | 72 |
| bracket_opt_cycle3_new | CORE_E | 1.26711 | 1.26711 | 1.35708 | 48 |
