# Step B: derive rho_hot (C10, Diamond L 12, base 0.27, h 0.45 voxel global)

| rho_hot | mass kg | k N/mm | lattice raw MPa | SF raw | lattice p99.9 | skin raw | skin p99.9 |
|---|---|---|---|---|---|---|---|
| 0.27 (uniform) | 0.2798 | 6824 | 739 | 1.19 | 469 | 515 | 429 |
| 0.32 | 0.2819 | 7056 | 685 | 1.29 | 400 | 502 | 418 |
| **0.36 (C10)** | 0.2836 | 7222 | 506 | 1.74 | 359 | 501 | 411 |
| 0.40 | 0.2852 | 7360 | 477 | 1.85 | 340 | 499 | 403 |

Rule: rho_hot = the smallest value at which the global lattice raw peak is <= 588.35 MPa (SF 1.5).
- Linear interpolation between 0.32 and 0.36 puts the crossing at rho_hot ~ 0.342.
- 0.36 is the smallest sweep point that passes, with SF 1.74 for margin against the unconverged voxel peak.
- Going from 0.36 to 0.40 adds 1.6 g and lowers the peak by only 6 %. So 0.36 is kept, and the geometry for step A is unchanged.

Skin values hardly move (skin raw 499–515 MPa, set by the skin geometry), so rho_hot controls only the lattice junction.
Decks: build_global_c10.py cases c10b_hot27/32/40; verify JSONs in this folder.
