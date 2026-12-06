# Shell Hotspots (`SHELL_E`, Top 20 by Max Mises)

- **ODB**: `D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\bracket_opt_shellfb_new\iter4_graded_opt.odb` (iter 4)
- **Step / Frame**: `Load` / `Increment      1: Step Time =    1.000`
- **Bolt-hole axes**: `(x, y) = (9.5, +-9.5), (47.5, +-9.5)` for `z in [14, 17]` mm
- **Ring bore axis**: `(x, z) = (111, 14)` along `y` (radius `8` mm)
- **Summary**: `bolt-hole edge`: 18, `ring bore`: 0, `other`: 2

| Rank | Element | Max Mises (MPa) | Centroid X (mm) | Centroid Y (mm) | Centroid Z (mm) | Dist Bolt Axis (mm) | Dist Ring Axis (mm) | Guess |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 71175 | 849.54 | 60.60 | -18.99 | 58.03 | 44.11 | 66.93 | other |
| 2 | 157100 | 615.47 | 50.38 | 10.24 | 14.20 | 2.97 | 60.62 | bolt-hole edge |
| 3 | 85375 | 602.30 | 49.98 | -11.09 | 14.21 | 2.95 | 61.02 | bolt-hole edge |
| 4 | 171130 | 581.84 | 50.48 | -8.96 | 14.24 | 3.03 | 60.52 | bolt-hole edge |
| 5 | 29173 | 542.85 | 50.39 | 10.71 | 14.20 | 3.14 | 60.61 | bolt-hole edge |
| 6 | 156859 | 538.23 | 49.94 | -7.87 | 14.19 | 2.94 | 61.06 | bolt-hole edge |
| 7 | 141374 | 521.46 | 50.70 | -9.41 | 14.24 | 3.20 | 60.30 | bolt-hole edge |
| 8 | 85701 | 518.01 | 50.18 | -10.21 | 14.38 | 2.77 | 60.82 | bolt-hole edge |
| 9 | 60150 | 514.35 | 50.47 | -10.19 | 16.78 | 3.05 | 60.60 | bolt-hole edge |
| 10 | 131386 | 508.37 | 50.34 | -10.83 | 14.21 | 3.13 | 60.66 | bolt-hole edge |
| 11 | 16064 | 506.98 | 50.23 | 8.85 | 14.38 | 2.81 | 60.77 | bolt-hole edge |
| 12 | 171129 | 505.79 | 50.56 | -8.48 | 14.24 | 3.23 | 60.44 | bolt-hole edge |
| 13 | 26205 | 503.35 | 49.84 | 10.94 | 14.38 | 2.75 | 61.16 | bolt-hole edge |
| 14 | 59678 | 497.43 | 50.67 | 10.01 | 14.42 | 3.21 | 60.33 | bolt-hole edge |
| 15 | 97733 | 494.82 | 50.73 | 9.57 | 14.23 | 3.23 | 60.27 | bolt-hole edge |
| 16 | 29381 | 490.06 | 49.15 | -12.02 | 14.21 | 3.02 | 61.85 | bolt-hole edge |
| 17 | 81520 | 482.51 | 50.31 | -8.18 | 14.44 | 3.11 | 60.69 | bolt-hole edge |
| 18 | 25765 | 472.22 | 103.68 | -4.95 | 26.08 | 57.09 | 14.13 | other |
| 19 | 81541 | 469.85 | 49.97 | -11.26 | 16.75 | 3.03 | 61.09 | bolt-hole edge |
| 20 | 59664 | 467.85 | 50.27 | 9.09 | 16.62 | 2.80 | 60.79 | bolt-hole edge |

## Per-Element Guess

- **#1 Elem 71175** (849.54 MPa @ `(60.60, -18.99, 58.03)`): `other` (d_bolt=44.11 mm, d_ring=66.93 mm)
- **#2 Elem 157100** (615.47 MPa @ `(50.38, 10.24, 14.20)`): `bolt-hole edge` (d_bolt=2.97 mm, d_ring=60.62 mm)
- **#3 Elem 85375** (602.30 MPa @ `(49.98, -11.09, 14.21)`): `bolt-hole edge` (d_bolt=2.95 mm, d_ring=61.02 mm)
- **#4 Elem 171130** (581.84 MPa @ `(50.48, -8.96, 14.24)`): `bolt-hole edge` (d_bolt=3.03 mm, d_ring=60.52 mm)
- **#5 Elem 29173** (542.85 MPa @ `(50.39, 10.71, 14.20)`): `bolt-hole edge` (d_bolt=3.14 mm, d_ring=60.61 mm)
- **#6 Elem 156859** (538.23 MPa @ `(49.94, -7.87, 14.19)`): `bolt-hole edge` (d_bolt=2.94 mm, d_ring=61.06 mm)
- **#7 Elem 141374** (521.46 MPa @ `(50.70, -9.41, 14.24)`): `bolt-hole edge` (d_bolt=3.20 mm, d_ring=60.30 mm)
- **#8 Elem 85701** (518.01 MPa @ `(50.18, -10.21, 14.38)`): `bolt-hole edge` (d_bolt=2.77 mm, d_ring=60.82 mm)
- **#9 Elem 60150** (514.35 MPa @ `(50.47, -10.19, 16.78)`): `bolt-hole edge` (d_bolt=3.05 mm, d_ring=60.60 mm)
- **#10 Elem 131386** (508.37 MPa @ `(50.34, -10.83, 14.21)`): `bolt-hole edge` (d_bolt=3.13 mm, d_ring=60.66 mm)
- **#11 Elem 16064** (506.98 MPa @ `(50.23, 8.85, 14.38)`): `bolt-hole edge` (d_bolt=2.81 mm, d_ring=60.77 mm)
- **#12 Elem 171129** (505.79 MPa @ `(50.56, -8.48, 14.24)`): `bolt-hole edge` (d_bolt=3.23 mm, d_ring=60.44 mm)
- **#13 Elem 26205** (503.35 MPa @ `(49.84, 10.94, 14.38)`): `bolt-hole edge` (d_bolt=2.75 mm, d_ring=61.16 mm)
- **#14 Elem 59678** (497.43 MPa @ `(50.67, 10.01, 14.42)`): `bolt-hole edge` (d_bolt=3.21 mm, d_ring=60.33 mm)
- **#15 Elem 97733** (494.82 MPa @ `(50.73, 9.57, 14.23)`): `bolt-hole edge` (d_bolt=3.23 mm, d_ring=60.27 mm)
- **#16 Elem 29381** (490.06 MPa @ `(49.15, -12.02, 14.21)`): `bolt-hole edge` (d_bolt=3.02 mm, d_ring=61.85 mm)
- **#17 Elem 81520** (482.51 MPa @ `(50.31, -8.18, 14.44)`): `bolt-hole edge` (d_bolt=3.11 mm, d_ring=60.69 mm)
- **#18 Elem 25765** (472.22 MPa @ `(103.68, -4.95, 26.08)`): `other` (d_bolt=57.09 mm, d_ring=14.13 mm)
- **#19 Elem 81541** (469.85 MPa @ `(49.97, -11.26, 16.75)`): `bolt-hole edge` (d_bolt=3.03 mm, d_ring=61.09 mm)
- **#20 Elem 59664** (467.85 MPa @ `(50.27, 9.09, 16.62)`): `bolt-hole edge` (d_bolt=2.80 mm, d_ring=60.79 mm)
