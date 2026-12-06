# C6 - Anisotropic shear modulus

**Common:** Ti-6Al-4V LPBF bracket, load Fx +4000 N / Fz -4000 N on the R8 ring bore, sigma_y 882.5 MPa, target SF 1.5 (raw max von Mises <= 588 MPa).

## Mesh
One conformal C3D10 mesh, 1.6 mm seed, 185,740 tets (109,721 skin / 76,019 core); core tets tagged by centroid. 2 mm solid skin. +1.0 mm local skin.

## Lattice
Homogenised: each core tet gets RVE-derived lattice properties (no explicit lattice geometry). Cubic anisotropy (KUBC/PBC G/E) added, re-optimised.

## Results
- Mass 0.2806 kg, stiffness 7,392 N/mm, core min SF 1.102, 165 elements < 1.65. Worse: Schwarz-P in the bend attracts shear.

## Pictures

![Core mesh](img/mesh_core_iso.png)
*Core mesh*

![Core von Mises](img/core_mises_iso.png)
*Core von Mises*

![Lattice selection, half cut y = 0](img/lattice_halfcut_y0_cycle6_blended.png)
*Lattice selection, half cut y = 0*
