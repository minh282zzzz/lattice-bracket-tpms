# Graded Diamond cycle

**Common:** Ti-6Al-4V LPBF bracket, load Fx +4000 N / Fz -4000 N on the R8 ring bore, sigma_y 882.5 MPa, target SF 1.5 (raw max von Mises <= 588 MPa).

## Mesh
C3D10 skin 204,778 elements tied to C3D8 voxel lattice 151,357 elements, h 0.45 mm.

## Lattice
Explicit graded Diamond, L = 10 mm, rho 0.24 -> 0.36.

## Results
- Mass 0.2721 kg, stiffness 7,126 N/mm; lattice SF raw 1.78 / p99.9 2.24; skin SF raw 1.82.

## Pictures

![Graded Diamond against C8](img/fig_graded_vs_c8.png)
*Graded Diamond against C8*

![Skin mesh quality](img/fig_skin_mesh_quality_histograms.png)
*Skin mesh quality*
