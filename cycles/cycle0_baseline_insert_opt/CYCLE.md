# C0 - Baseline and yield-input comparison

**Common:** Ti-6Al-4V LPBF bracket, load Fx +4000 N / Fz -4000 N on the R8 ring bore, sigma_y 882.5 MPa, target SF 1.5 (raw max von Mises <= 588 MPa).

## Mesh
One conformal C3D10 mesh, 1.6 mm seed, 185,740 tets (109,721 skin / 76,019 core); core tets tagged by centroid. 2 mm solid skin. Supports: R2.60 short holes.

## Lattice
Homogenised Gyroid/I-WP zones; old (Gibson-Ashby) vs new (RVE) lattice yield values.

## Results
- Sanity run Gyroid 0.40: core max vM 88.3 MPa, stiffness 6,538 N/mm; Gyroid 0.25: 63.8 MPa, 5,533 N/mm.
- Fixed the BREP-with-voids import (core carried no load in the first run).

## Pictures

![Shell (blue) and core (orange)](img/01_assembly_shell_blue_core_orange.png)
*Shell (blue) and core (orange)*

![Section y = 0, von Mises 0-300 MPa](img/05_cut_Y0_mises_0-300MPa.png)
*Section y = 0, von Mises 0-300 MPa*
