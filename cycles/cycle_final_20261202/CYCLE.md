# Final Tier-1/Tier-2 matrix

**Common:** Ti-6Al-4V LPBF bracket, load Fx +4000 N / Fz -4000 N on the R8 ring bore, sigma_y 882.5 MPa, target SF 1.5 (raw max von Mises <= 588 MPa).

## Mesh
Skin skin_v2_lite 325,816 C3D10; 17 decks h 0.45 mm; Tier-2 submodels h 0.20 mm; 27 thin-wall cantilever benchmarks.

## Lattice
Explicit voxel lattices, L = 10 mm: five TPMS types at 20/35/50 % plus graded Diamond 24 -> 36 %.

## Results
- Graded Diamond: 0.2766 kg, 7,053 N/mm, lattice SF raw 1.56 at h 0.45 (+26.7 % over uniform at equal mass).
- h 0.20 submodels reach 665 MPa at a stair-step corner: not concluded.

## Pictures

![Graded core](img/fig_c9_core_iso_en.png)
*Graded core*

![Mesh sensitivity](img/fig_c9_mesh_sens_en.png)
*Mesh sensitivity*

![Buckling modes](img/fig_c9_buckle_en.png)
*Buckling modes*
