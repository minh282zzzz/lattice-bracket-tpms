# C6b - +1.5 mm skin, PBC anisotropy (best homogenised)

**Common:** Ti-6Al-4V LPBF bracket, load Fx +4000 N / Fz -4000 N on the R8 ring bore, sigma_y 882.5 MPa, target SF 1.5 (raw max von Mises <= 588 MPa).

## Mesh
One conformal C3D10 mesh, 1.6 mm seed, 185,740 tets (109,721 skin / 76,019 core); core tets tagged by centroid. 2 mm solid skin. +1.5 mm local skin.

## Lattice
Homogenised: each core tet gets RVE-derived lattice properties (no explicit lattice geometry). Periodic-BC cubic anisotropy.

## Results
- Mass 0.2864 kg, stiffness 7,946 N/mm, core min SF 1.670, 0 elements < 1.65: meets target.
- Skin SF filtered 2.101 (420 MPa at the ring-arm fillet), p99.9 2.499; raw 1.28 from one distorted tet.

## Pictures

![Core von Mises](img/core_mises_iso.png)
*Core von Mises*

![Core von Mises, section y = 0](img/core_mises_cutY0.png)
*Core von Mises, section y = 0*

![Lattice selection, half cut y = 0](img/lattice_halfcut_y0_cycle6b_blended.png)
*Lattice selection, half cut y = 0*
