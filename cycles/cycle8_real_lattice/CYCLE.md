# C8 - Real lattice geometry baselines

**Common:** Ti-6Al-4V LPBF bracket, load Fx +4000 N / Fz -4000 N on the R8 ring bore, sigma_y 882.5 MPa, target SF 1.5 (raw max von Mises <= 588 MPa).

## Mesh
Separate mirror-symmetric C3D10 skin (188,286 elements) tied to explicit C3D8 voxel cores; h 0.35 mm (test) and 0.45 mm (coarse).

## Lattice
Explicit voxel TPMS, cell L = 8 mm, uniform rho 0.25: Diamond, Gyroid, I-WP, Schwarz-P (about 330k lattice voxels each).

## Results
- Diamond best: 0.2736 kg, 6,975 N/mm, lattice SF raw 1.27 / p99.9 1.72.
- All four fail raw SF 1.5 at stair-stepped skin-lattice junctions in the arm-root bend.

## Pictures

![Diamond lattice core, von Mises](img/c8_coarse_diamond_mises_lattice_iso.png)
*Diamond lattice core, von Mises*

![Whole bracket, von Mises](img/c8_coarse_diamond_mises_whole_iso.png)
*Whole bracket, von Mises*
