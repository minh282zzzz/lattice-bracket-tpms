# Step A: smooth (body-fitted) junction submodels, C10 (Diamond 0.27 -> 0.36, L 12)

Method (`tools/build_smooth_sub_c10.py`):
- Solid = F <= 0, with F = smooth-min(sheet signed distance, skin signed distance, R_fil).
- Voxels are chosen by F, then the free-surface nodes are moved onto F = 0, so there are no stair-step corners.
- The driver is the C10 global displacements on the cut faces, as for the voxel submodels.
- Element type C3D8. Stats cover lattice elements >= 1.5 mm inside the cut faces (`post_c10.py`, which uses the true centroids).

| job | R_fil mm | box ± mm | h mm | DOF | raw max MPa | SF raw | p99.9 | vol.avg R0.30 |
|---|---|---|---|---|---|---|---|---|
| voxel (C10, reference) | 0 (sharp) | 7 | 0.30/0.20/0.15 | ≤1.10 M | 501 / 633 / 718 | 1.23 at 0.15 | 456 / 473 / 454 | — |
| c10s_h030/020/015_box7 | 0.5 | 7 | 0.30/0.20/0.15 | ≤1.11 M | 485 / 500 / 545 | 1.62 at 0.15 | 426 / 427 / 422 | 333 / 353 / 269 |
| c10s_h015/010_box4 | 0.5 | 4 | 0.15/0.10 | ≤0.81 M | 557 / 605 | 1.46 at 0.10 | 507 / 489 | 278 / 263 |
| c10s_h015/010_box4_r10 | 1.0 | 4 | 0.15/0.10 | ≤0.83 M | 494 / 528 | 1.67 at 0.10 | 435 / 422 | 333 / 334 |
| c10s_h010/007_box3_r10 | 1.0 | 3 | 0.10/0.07 | ≤1.12 M | 465 / 501 | 1.76 at 0.07 | 425 / 427 | 256 / 240 |

Findings:
1. Smooth geometry removes most of the divergence. At h 0.15 the voxel peak is 718 MPa; the smooth peak is 545 MPa with a 0.5 mm fillet and 494 MPa with a 1.0 mm fillet.
2. The peak sits where the Diamond sheet meets the inner skin wall, 0.4 mm from the flat wall at [104.5, 1.9, 63.9]. That is a sheet-to-wall corner, so its value depends on the fillet radius.
3. **The 5 % pass rule is not met.** With R_fil 1.0 the raw peak still rises 6.8–7.8 % per refinement (1.5x).
   - All raw values with R_fil 1.0 are ≤ 528 MPa, which is SF ≥ 1.67 against the 588 MPa limit.
   - With R_fil 0.5 the h 0.10 peak is 605 MPa, which is above the limit.
4. p99.9 and the 0.30 mm volume averages change by less than 5 % between levels (422–435 MPa and about 333 MPa for R_fil 1.0). This is the G1 fallback evidence.

**Conclusion for condition 1:**
- With a 1.0 mm sheet-to-skin fillet, the junction meets SF ≥ 1.5 on every mesh tested, and p99.9 has converged.
- The raw peak has not formally converged. If the +7 % per level trend held for one more level, the peak would be about 565 MPa, still under 588. That figure is extrapolated, not computed.
- With a 0.5 mm fillet the junction does not pass.
- Design change carried forward: a 1.0 mm fillet where the sheets meet the skin. This is a local fillet, not solid core.

## Box ±2.2 series (R_fil 1.0, centre [104.83, 1.65, 63.52]) — raw peak converged
| h mm | DOF | raw max MPa | SF raw | p99.9 |
|---|---|---|---|---|
| 0.10 | 0.19 M | 483.87 | 1.824 | 466.78 |
| 0.07 | 0.54 M | 514.29 | 1.716 | 490.87 |
| 0.05 | 1.44 M | 525.94 | 1.678 | 500.10 |
0.07 → 0.05: +2.3 % (< 5 % rule). Static sign-off closed for the 1.0 mm sheet-to-skin fillet. In DACN EN+VI (tab:c10_smooth, sec:c10b, abstracts, key findings), figure regenerated.
