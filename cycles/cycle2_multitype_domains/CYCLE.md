# C2 - Four lattice domains

**Common:** Ti-6Al-4V LPBF bracket, load Fx +4000 N / Fz -4000 N on the R8 ring bore, sigma_y 882.5 MPa, target SF 1.5 (raw max von Mises <= 588 MPa).

## Mesh
One conformal C3D10 mesh, 1.6 mm seed, 185,740 tets (109,721 skin / 76,019 core); core tets tagged by centroid. 2 mm solid skin. Supports: both faces of all 4 bolt holes.

## Lattice
Homogenised: each core tet gets RVE-derived lattice properties (no explicit lattice geometry). D1 Gyroid 0.25, D2 Diamond 0.40, D3 Schwarz-P 0.40, D4 I-WP 0.40.

## Results
- Mass 0.2788 kg, stiffness 7,239 N/mm, core min SF 1.327, 38 elements < 1.65. Small gain.

## Pictures

![Core mesh](img/mesh_core_iso.png)
*Core mesh*

![Core von Mises](img/core_mises_iso.png)
*Core von Mises*

![Lattice domains, half cut y = 0](img/lattice_halfcut_y0_cycle2_blended.png)
*Lattice domains, half cut y = 0*
