# Cycle 8 report: real-geometry TPMS lattice + separate skin (run 2026-11-29 00:28–00:50)

## 1. Model
- **Skin:** a true hollow skin solid, built in Abaqus as the filled solid minus the cavity.
  - 47,651 mm³; split into 64 partition cells (6 mm bolt-hole boxes, z = 20, y = 0).
  - C3D10 at a 1.6 mm seed, 24 elements around each hole.
  - The R0.25 rounds are meshed as straight lines; the mesh is mirror-exact about y = 0.
  - 188,286 elements, 313,810 nodes.
- **Lattice:** the real TPMS sheet walls as C3D8 voxels.
  - ρ 0.25 (voxel value exactly 0.2500) with an 8 mm cell.
  - Tied to the skin's inner surface (tie tolerance 0.6 mm).
- **Material:** Ti-6Al-4V (E 113,763 MPa, ν 0.35, σy 882.5 MPa) for both skin and lattice. So the lattice stress is the real wall stress, with SF = 882.5 / σvM.
- **Supports and load:**
  - Both faces of all 4 bolt holes fixed.
  - Fx +4000 N and Fz −4000 N spread evenly over the R8 bore. Full model, no symmetry condition.
- **Solver:** linear static, iterative solver, 4 CPUs.
- **Two lattice meshes:**
  - *coarse:* h 0.45 mm, about 154k voxels, 1.8–2.05M DOF;
  - *test:* h 0.35 mm, about 330k voxels, 2.6–3.0M DOF.
- **Run time:** about 2 minutes per coarse job and 3 minutes per test job, 22 minutes for all 8. Peak free space on D: never dropped below 105 GB, and scratch was cleaned after each job.

## 2. Results (test mesh h 0.35 mm; coarse mesh in brackets)
Stress is the per-element maximum von Mises over the integration points, in MPa. Mass is for the full part.

| Type | Mass (kg) | Stiffness (N/mm) | Max U (mm) | Skin σ min / mean / p99 / **max** | Skin SF max / p99.9 | Lattice σ min / mean / p99 / **max** | Lattice SF raw / p99.9 | Lattice elements SF < 1.5 |
|---|---:|---:|---:|---|---|---|---|---:|
| Gyroid | 0.2733 | 6,892 (6,865) | 1.553 | 0 / 57.8 / 329 / **497** | 1.77 / 2.01 | 0 / 65.2 / 360 / **757** (659) | 1.17 (1.34) / 1.73 | 81 (29) |
| Diamond | 0.2736 | **6,975** (6,898) | 1.536 | 0 / 56.8 / 327 / **507** | 1.74 / 2.01 | 0 / 67.0 / 369 / **697** (719) | **1.27** (1.23) / 1.72 | **60** (77) |
| I-WP | 0.2727 | 6,868 (6,839) | 1.560 | 0 / 57.7 / 332 / **507** | 1.74 / 1.97 | 0 / 68.4 / 389 / **915** (896) | **0.97** (0.99) / 1.63 | 159 (104) |
| Schwarz P | 0.2731 | 6,798 (6,766) | 1.569 | 0 / 59.0 / 334 / **509** | 1.74 / 1.96 | 0 / 65.2 / 338 / **849** (774) | 1.04 (1.14) / **1.79** | 90 (54) |

- **Mass split:** skin 0.2108 kg + lattice 0.062 kg.
- **Whole part:** maximum stress = the lattice maximum (697–915 MPa), so whole-part raw SF 0.97–1.27. Whole-part p99.9 SF is set by the skin (1.96–2.01).
- **Where the peaks are:**
  - skin maximum at the arm, around (116, −4.5, 62), or (103, ±0.6, 62) for Schwarz P;
  - lattice maximum where the lattice meets the skin, at the arm root, x 102–105, z 64–72.

## 3. Mesh comparison (h 0.45 → 0.35 mm)

| Quantity | Change |
|---|---|
| Stiffness | +0.4 % to +1.1 % (converging) |
| Max displacement | −0.4 % to −1.1 % |
| Skin max / p99 stress | within 2 %; the skin mesh is the same, so the skin result is mesh-stable |
| Lattice p99 stress | −3 % to −4 % |
| Lattice max stress | −3 % to +15 %; does not converge (single voxel corners at the tie) |
| Lattice elements SF < 1.5 | changes a lot (29 → 81 for Gyroid); peak-driven, not reliable |

**Conclusion:** stiffness, mass, skin stress and lattice p99/p99.9 can be used for comparing the types. The raw lattice maximum and minimum SF cannot: they come from stair-stepped voxel corners where the lattice is tied to the skin, the same effect as the cycle-5 submodel. A smooth (blended, marching-cubes) lattice surface would be needed to judge the true peaks.

## 4. Distorted elements (from every job's .dat)

| Part | Distorted | Worst quality | Below 0.01 |
|---|---:|---:|---:|
| Skin (C3D10) | 48, the same in all 8 jobs | 0.00147 | 8 |
| Lattice (C3D8 voxels) | **0** | – | – |

- **Lattice:** perfect cubes, so no distorted elements.
- **Skin:** the 48 sit mostly on the side walls (y = ±19) and are not at the stress peaks. Skin max stress is at the arm, and the spike filter dropped only 10–32 isolated skin elements.

## 5. Ranking (uniform ρ 0.25, same mass about 0.273 kg)
1. **Diamond:** stiffest (6,975 N/mm), best lattice raw SF (1.27), fewest lattice elements under 1.5.
2. **Gyroid:** second stiffest; similar lattice p99.9 SF (1.73).
3. **Schwarz P:** least stiff, but best lattice p99.9 SF (1.79).
4. **I-WP:** worst lattice peaks (raw SF 0.97, 159 elements under 1.5).

**Against the homogenised cycles:**
- C1 (gyroid ladder, short-hole supports): 0.2797 kg, 6,280 N/mm.
- C6b (best design): 0.2864 kg, 7,946 N/mm.
- **C8 real lattice:** about 0.273 kg, 6,800–6,975 N/mm. It is lighter than both, because the core is uniformly ρ 0.25 with no local skin thickening, and softer than C6b. The skin SF (1.72–1.78) is lower than C6b's filtered 2.10, because C8 has no +1.5 mm arm thickening.

## 6. Files
- **Results:** `<type>_coarse/` and `<type>_test/`: `c8_<type>.odb` and `c8_<type>_results.json`; tables in `CYCLE8_COARSE_COMPARE.md` and `CYCLE8_TEST_COMPARE.md`.
- **Figures:** `figures/c8_<mesh>_<type>_{mises_whole_iso, mises_skin_iso, mises_lattice_iso, mises_lattice_side, mesh_iso}.png`. The colour scale is capped at p99.9, and grey marks values above the cap.
- **Distortion data:** `DISTORTION_CHECK.json`.
- **Scripts:** `plot_cycle8.py`, `check_cycle8_distortion.py`, `post_cycle8.py`, `run_cycle8_all.sh`.
