# Cycle 8 comparison

C8 is real-geometry lattice, uniform rho 0.25, cell 8 mm, all-hole supports, full test model, coarse mesh. Mass and stiffness refer to the full bracket. Stresses are MPa; coordinates and displacements are mm.

| type | mass kg | stiffness N/mm | max U mm | skin SF raw / filtered / p99.9 | lattice SF raw / p99.9 | lattice elems SF<1.5 | wall mm | rho voxel |
|---|---:|---:|---:|---|---|---:|---:|---:|
| gyroid | 0.273187 | 6865.30 | 1.560481 | 1.775 / 1.775 / 1.994 | 1.338 / 1.725 | 29 | 0.654 | 0.2500 |
| diamond | 0.273094 | 6897.92 | 1.552768 | 1.726 / 1.726 / 1.982 | 1.228 / 1.627 | 77 | 0.533 | 0.2500 |
| iwp | 0.272628 | 6839.30 | 1.566884 | 1.734 / 1.734 / 1.959 | 0.985 / 1.536 | 104 | 0.554 | 0.2500 |
| schwarzp | 0.272988 | 6765.61 | 1.576336 | 1.718 / 1.718 / 1.939 | 1.140 / 1.733 | 54 | 0.873 | 0.2500 |
| C1 homogenised gyroid ladder (short-hole BC) | 0.2797 | 6280 | - | - | 1.317 / - (core) | - | - | - |
| C6b best homogenised design | 0.2864 | 7946 | - | - / 2.101 / 2.499 | 1.670 / - (core) | - | - | - |

Reference core SF values describe homogenised cores. C8 percentiles use per-element maximum integration-point Mises; skin filtering excludes isolated peaks above 1.5 times the largest neighbouring element median-IP Mises (shared corner nodes, self excluded). SF null in JSON means infinite SF at zero stress.

Rows may include results saved by an earlier invocation; rerun each type after replacing its ODB.
