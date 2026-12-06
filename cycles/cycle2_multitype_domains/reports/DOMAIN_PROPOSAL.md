# Lattice infill domain proposal (cycle 2)

Basis: lattice-only result `bracket_opt_latticeonly_new` iter 6, principal stresses per core element (`PRINCIPAL_DIRS.md`).

| Domain | Seed lattice | Rule | Core elements | Share |
|---|---|---|---:|---:|
| D1 filler | gyroid 0.25 | Mises < 15 MPa (near-idle) | 54292 | 71.4 % |
| D2 general | Diamond 0.40 | 15-33 MPa, any direction | 14139 | 18.6 % |
| D3 z-uniaxial hot | Schwarz P 0.40, cube axes on x/y/z | Mises >= 33, uniaxial (|s1|>2|s2|,|s3|), s1 along z (|cos|>=0.8) | 4880 | 6.4 % |
| D4 multiaxial hot | I-WP 0.40 -> Diamond 0.60 | Mises >= 33, not z-uniaxial | 2708 | 3.6 % |

Saturated last cycle (gyroid 0.80 and still SF < 1.65): 5 elements, circled in the plot.

![sections](domain_sections.png)
![3d](domain_3d.png)
