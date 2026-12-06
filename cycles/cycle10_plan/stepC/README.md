# Step C: fatigue screen (G2), C10 global

- Load cycle 0 -> F (R = 0): sigma_a = sigma_m = sigma_max / 2. Goodman: n = 1 / (sigma_a/S_e + sigma_m/S_u), S_u := sigma_y = 882.5 MPa (conservative).
- S_e (R = -1, 10^7-range fatigue limit, LPBF Ti-6Al-4V, stress relieved, 30 Hz): as-built 150 MPa, ground 200 MPa (top of the 150-200 MPa range reported). Source: Asherloo et al., "Fatigue performance of laser powder bed fusion hydride-dehydride Ti-6Al-4V powder", Additive Manufacturing (2022), doi 10.1016/j.addma.2022.103117. HDH powder; the paper reports spherical-powder data as similar. Wrought: 550-750 MPa.
- Script: `fatigue_screen.py <verify.json>`; table: `fatigue_c10.md`.

Result: n < 1 at the skin and lattice peaks (0.51 as-built / 0.65 ground) and at the lattice p99.9 (0.71 / 0.91).
Since the response is linear, n equals the load fraction that could cycle 10^7 times: about 0.5 F as-built and 0.65 F ground, measured at the peaks.
**C10 does not pass a 10^7-cycle screen at the full 4000 N amplitude.** It passes only if the full load is a rare static limit load and the cyclic load is <= ~0.5 F.

Limits: no size, notch-sensitivity or defect statistics; the peaks are from the voxel model (stair-step); there is one data source, and the scatter is large. This is a screen, not a qualification.
