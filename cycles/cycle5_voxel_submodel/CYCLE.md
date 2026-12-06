# C5 - Explicit voxel submodel of C4

**Common:** Ti-6Al-4V LPBF bracket, load Fx +4000 N / Fz -4000 N on the R8 ring bore, sigma_y 882.5 MPa, target SF 1.5 (raw max von Mises <= 588 MPa).

## Mesh
Voxel C3D8 submodel, h 0.15 mm, about 633k voxels in a 16 x 10 x 22 mm box, driven by C4 displacements.

## Lattice
First explicit TPMS geometry (voxels) at the C4 hot spot.

## Results
- Raw SF 1.06, interior walls 1.15; bulk walls safe (p99.9 SF 2.42-2.54).
- Peaks sit at voxel stair-step corners: smooth geometry needed for sign-off.

## Pictures

![Submodel lattice von Mises](img/sub_lattice_mises_iso.png)
*Submodel lattice von Mises*

![Submodel section y = 0](img/sub_mises_cutY0.png)
*Submodel section y = 0*

![Stress distribution](img/cycle5_submodel_stress_dist.png)
*Stress distribution*
