# Cycle 8 comparison

C8 is real-geometry lattice, uniform rho 0.25, cell 8 mm, all-hole supports, full test model, coarse mesh. Mass and stiffness refer to the full bracket. Stresses are MPa; coordinates and displacements are mm.

| type | mass kg | stiffness N/mm | max U mm | skin SF raw / filtered / p99.9 | lattice SF raw / p99.9 | lattice elems SF<1.5 | wall mm | rho voxel |
|---|---:|---:|---:|---|---|---:|---:|---:|
| gyroid | 0.273268 | 6892.46 | 1.553327 | 1.774 / 1.774 / 2.010 | 1.166 / 1.725 | 81 | 0.654 | 0.2500 |
| diamond | 0.273626 | 6974.80 | 1.536330 | 1.740 / 1.740 / 2.011 | 1.265 / 1.720 | 60 | 0.533 | 0.2500 |
| iwp | 0.272664 | 6868.05 | 1.560036 | 1.742 / 1.742 / 1.972 | 0.965 / 1.626 | 159 | 0.554 | 0.2500 |
| schwarzp | 0.273058 | 6798.05 | 1.568830 | 1.735 / 1.735 / 1.962 | 1.039 / 1.790 | 90 | 0.873 | 0.2500 |
| C1 homogenised gyroid ladder (short-hole BC) | 0.2797 | 6280 | - | - | 1.317 / - (core) | - | - | - |
| C6b best homogenised design | 0.2864 | 7946 | - | - / 2.101 / 2.499 | 1.670 / - (core) | - | - | - |

Reference core SF values describe homogenised cores. C8 percentiles use per-element maximum integration-point Mises; skin filtering excludes isolated peaks above 1.5 times the largest neighbouring element median-IP Mises (shared corner nodes, self excluded). SF null in JSON means infinite SF at zero stress.

Rows may include results saved by an earlier invocation; rerun each type after replacing its ODB.
