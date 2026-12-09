# RUN CHECKLIST (copy this block for each run)

Copy this block into the cycle's `CYCLE.md` or `RESULTS.md` for every new run. Stop at the first failed check and fix it before going on.

## A. Before solving (2 min)
```
Run name:          (parameters in the name, e.g. c10s_h005_box2_r10)
Question / RQ:     
Quantity:          
Extraction:        IP max | element max | nodal avg ; domain SKIN | LATTICE | WHOLE | INTERIOR ; raw | p99.9
Pass criterion:    (e.g. sigma <= 588.4 MPa and last-step change < 5 %)
Hand estimate:     (expected range and why)
Baseline run:      (run to compare against; change ONE thing vs it)
Preflight:         DOF ___  scratch ___ GB  free ___ GB  -> OK / blocked
```

## B. After solving (read the *_verify.json)
- [ ] `.sta` says COMPLETED; no error in `.msg`/`.dat`; tie warnings counted.
- [ ] Force and moment rel. error < 1e-6; no reaction outside the BC set.
- [ ] ALLWK = ALLSE.
- [ ] Mass matches the change made vs baseline (sign and size).
- [ ] Deformed shape (scaled) looks physical: no free-flying or wrongly fixed regions.
- [ ] Peak location: not on a BC edge or a submodel cut face; if at a sharp corner, treat it as a singularity.
- [ ] Mesh: ≥ 3 levels of h for any stress used as a result; last-step change recorded.
- [ ] Result within the hand estimate? If not, explain before using it.

## C. Record
- [ ] Add the run to `docs/data_status.json` with a status (VERIFIED_FINAL / LEGACY_HISTORY / INVALID / OOM / SUSPECT_UNCHECKED) and its extraction rule.
- [ ] Run `python docs/export_snapshot.py` (needs PROJECT_ROOT set).
- [ ] Failed or wrong runs are kept and labelled INVALID with the reason, never deleted from the manifest.

## D. Before writing it into a report
- [ ] Number taken from DATA_SNAPSHOT.md, not from an ODB contour legend.
- [ ] `python docs/check_tex.py <report.tex>` gives no new rule hits.
- [ ] Say which RQ it answers, what could make it wrong, and whether the conclusion survives a mesh or assumption change.
- [ ] Open uncertainty written as a limit (for example "still +2.3 % on last step").
