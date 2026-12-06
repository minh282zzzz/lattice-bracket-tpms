# C1 - Gyroid density ladder

**Common:** Ti-6Al-4V LPBF bracket, load Fx +4000 N / Fz -4000 N on the R8 ring bore, sigma_y 882.5 MPa, target SF 1.5 (raw max von Mises <= 588 MPa).

## Mesh
One conformal C3D10 mesh, 1.6 mm seed, 185,740 tets (109,721 skin / 76,019 core); core tets tagged by centroid. 2 mm solid skin. Supports: R2.60 short holes.

## Lattice
Homogenised: each core tet gets RVE-derived lattice properties (no explicit lattice geometry). Gyroid, isotropic, density ladder.

## Results
- Mass 0.2797 kg, stiffness 6,280 N/mm, core min SF 1.317, 38 core elements < 1.65.
- Same design with all-hole supports (Ref): 7,211 N/mm (+15 %), SF unchanged.

## Pictures

![Core mesh](img/mesh_core_iso.png)
*Core mesh*

![von Mises, section y = 0](img/mises_cutY0.png)
*von Mises, section y = 0*

![Lattice zones, half cut y = 0](img/lattice_halfcut_y0_cycle1.png)
*Lattice zones, half cut y = 0*
