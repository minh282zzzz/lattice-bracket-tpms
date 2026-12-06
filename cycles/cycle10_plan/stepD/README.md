# Step D: printability, C10

- **Overhang** (`overhang.py`, `overhang.json`): share of the outer skin area whose normal points more than 45° downward, faces on the plate excluded.
  - Results: ±Y 7.96 %, +X 10.17 %, +Z 14.36 %, -Z 16.89 %, -X 18.10 %.
  - Choice: build along +Y, with the side face on the plate. This is the smallest support area (2,102 of 26,410 mm²).
  - TPMS sheets are self-supporting, so they are not counted.
- **Drain holes** (`drain_holes.py`): two Ø3 mm holes through the -Y wall at (x, z) = (4.5, 23.5) and (40.4, 34.4). These are the cavity's lowest flat patches for the +Y build.
  - 351 skin tets removed; deck `c10d_drain.inp`.
  - Global result: skin raw 500.9 MPa (unchanged), lattice raw 506.2 MPa (unchanged), k 7,221.8 N/mm (unchanged), mass 0.28349 kg (-0.13 g).
  - The holes sit in a low-stress zone. The hole edge is stair-stepped at the tet size, so its own stress is a screen.
- **Powder-escape throat** (`throat.py`, 0.0625 mm grid, 2x2x2 cells): Diamond L 12 gives 3.23 mm at rho 0.27 and 2.91 mm at rho 0.36.
  - Both are far above the 15–45 µm powder and close to the 3 mm drain holes.
- **Smooth STL** (`export_stl.py`): `c10_lattice_smooth.stl`, 593,744 triangles, 30 MB.
  - Lattice surface nodes are snapped onto the graded level set (|f−th| p99 0.029 in field units) from the h 0.45 grid.
  - The skin is the existing CAD solid. The 1.0 mm junction fillet is not in this STL; it has to be added in CAD (shortcut).
