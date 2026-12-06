# C4 - Local skin thickening

**Common:** Ti-6Al-4V LPBF bracket, load Fx +4000 N / Fz -4000 N on the R8 ring bore, sigma_y 882.5 MPa, target SF 1.5 (raw max von Mises <= 588 MPa).

## Mesh
One conformal C3D10 mesh, 1.6 mm seed, 185,740 tets (109,721 skin / 76,019 core); core tets tagged by centroid. 2 mm solid skin. +1.0 mm local skin at the arm (5,079 elements, 9.8 g).

## Lattice
Homogenised: each core tet gets RVE-derived lattice properties (no explicit lattice geometry). Merit selection as C3; hot spot Diamond 0.60 at (115, 0.2, 57).

## Results
- Mass 0.2821 kg, stiffness 7,687 N/mm, core min SF 1.401, 2 elements < 1.65. Big step.

## Pictures

![Core mesh](img/mesh_core_iso.png)
*Core mesh*

![Core von Mises](img/core_mises_iso.png)
*Core von Mises*

![Lattice selection, half cut y = 0](img/lattice_halfcut_y0_cycle4_blended.png)
*Lattice selection, half cut y = 0*
