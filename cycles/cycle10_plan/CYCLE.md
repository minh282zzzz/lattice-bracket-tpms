# C10 - Wall-compliant final design

**Common:** Ti-6Al-4V LPBF bracket, load Fx +4000 N / Fz -4000 N on the R8 ring bore, sigma_y 882.5 MPa, target SF 1.5 (raw max von Mises <= 588 MPa).

## Mesh
Global skin C3D10 + lattice C3D8 h 0.45 mm; body-fitted smooth junction submodels h 0.10 / 0.07 / 0.05 mm (box +-2.2 mm, fillet 1.0 mm).

## Lattice
Explicit graded Diamond, L = 12 mm, rho 0.27 -> 0.36; base-wall p5 0.675 mm (>= 0.635 mm).

## Results
- Mass 0.2836 kg (-38.3 %), stiffness 7,222 N/mm.
- Junction raw peak converged: 483.9 / 514.3 / 525.9 MPa, +2.3 % last step, SF 1.68.
- Reversed-load buckling lambda1 = 15.94; fatigue screen n = 0.51-0.65 at full load.

## Pictures

![Lattice voxel mesh](../../docs/figures/04_lattice_voxel_mesh_iso.png)
*Lattice voxel mesh*

![C10 core](img/fig_c10_core_en.png)
*C10 core*

![Smooth junction convergence](img/fig_c10_smooth_en.png)
*Smooth junction convergence*
