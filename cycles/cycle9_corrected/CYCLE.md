# C9 - Corrected conditions

**Common:** Ti-6Al-4V LPBF bracket, load Fx +4000 N / Fz -4000 N on the R8 ring bore, sigma_y 882.5 MPa, target SF 1.5 (raw max von Mises <= 588 MPa).

## Mesh
Global h 0.45 mm (skin C3D10 + lattice C3D8); voxel submodels h 0.30/0.20/0.15 mm, box +-7 mm; subspace buckling.

## Lattice
Graded Diamond L = 10 mm 24 -> 36 %, plus Diamond/Gyroid/Schwarz-P screens.

## Results
- Graded: 0.2766 kg, 7,053 N/mm, global lattice SF raw 1.56.
- Submodel raw peak 577.5 / 665.4 / 852.3 MPa for h 0.30 / 0.20 / 0.15: does not converge.
- Buckling eigenvalues negative (-15.4 ...) under the forward load.
