# Cycle index (LatticeOpt_20261125)

Run folders were moved here; a junction with the old name remains in the project root so scripts still work.
Shared (root): scripts, rve_check/ rve_sweep/ rve_kubc/, domain_proposal/domain_seed_zones.json, PAPER_NOTES, TOTAL_REPORT, HANDOFF*, RESULTS_DASHBOARD.md.

## cycle0_baseline_insert_opt
- results/bracket_opt  <- bracket_opt
- results/bracket_opt_sanity  <- bracket_opt_sanity
- results/bracket_opt_sy_old  <- bracket_opt_sy_old
- results/bracket_opt_sy_new  <- bracket_opt_sy_new
- results/bracket_opt_shellfb_new  <- bracket_opt_shellfb_new
- results/bracket_opt_shellfb_ring_new  <- bracket_opt_shellfb_ring_new
- figures/summary_figs  <- summary_figs
- figures/geometry_figs  <- geometry_figs
- figures/compare_shellfb.png  <- compare_shellfb.png
- figures/compare_ring.png  <- compare_ring.png
- reports/SUMMARY_old_vs_new_sy.md  <- SUMMARY_old_vs_new_sy.md
- reports/COMPARE_shellfb_vs_new.md  <- COMPARE_shellfb_vs_new.md
- reports/COMPARE_ring_vs_shellfb.md  <- COMPARE_ring_vs_shellfb.md
- reports/HOTSPOTS_shellfb.md  <- HOTSPOTS_shellfb.md
- reports/STATUS_NOTES.md  <- STATUS_NOTES.md
- reports/PARALLEL_PLAN_20261125.md  <- PARALLEL_PLAN_20261125.md

## cycle1_lattice_only
- results/bracket_opt_latticeonly_new  <- bracket_opt_latticeonly_new
- results/bracket_opt_latticeonly_aniso_new  <- bracket_opt_latticeonly_aniso_new
- results/bracket_opt_latticeonly_aniso_new_BROKEN_dupe  <- bracket_opt_latticeonly_aniso_new_BROKEN_dupe
- figures/bracket_opt_latticeonly_new  <- contour_figs/bracket_opt_latticeonly_new
- figures/lattice_halfcut_y0_cycle1.png  <- domain_proposal/lattice_halfcut_y0_cycle1.png
- figures/agy_report  <- agy_report
- reports/SUMMARY_REPORT_20261125.md  <- SUMMARY_REPORT_20261125.md
- reports/PRINCIPAL_DIRS.md  <- PRINCIPAL_DIRS.md
- reports/RESULTS_DASHBOARD_1752.md  <- RESULTS_DASHBOARD_1752.md

## cycle2_multitype_domains
- results/bracket_opt_latticeonly_bcall_new  <- bracket_opt_latticeonly_bcall_new
- results/bracket_opt_cycle2_new  <- bracket_opt_cycle2_new
- figures/bracket_opt_latticeonly_bcall_new  <- contour_figs/bracket_opt_latticeonly_bcall_new
- figures/bracket_opt_cycle2_new  <- contour_figs/bracket_opt_cycle2_new
- figures/domain_sections.png  <- domain_proposal/domain_sections.png
- figures/domain_3d.png  <- domain_proposal/domain_3d.png
- figures/lattice_halfcut_y0_proposed.png  <- domain_proposal/lattice_halfcut_y0_proposed.png
- figures/lattice_halfcut_y0.png  <- domain_proposal/lattice_halfcut_y0.png
- figures/lattice_halfcut_y0_cycle2.png  <- domain_proposal/lattice_halfcut_y0_cycle2.png
- figures/lattice_halfcut_y0_cycle2_blended.png  <- domain_proposal/lattice_halfcut_y0_cycle2_blended.png
- reports/COMPARE_CYCLE2.md  <- COMPARE_CYCLE2.md
- reports/DOMAIN_PROPOSAL.md  <- domain_proposal/DOMAIN_PROPOSAL.md

## cycle3_merit_selection
- results/bracket_opt_cycle3_new  <- bracket_opt_cycle3_new
- figures/bracket_opt_cycle3_new  <- contour_figs/bracket_opt_cycle3_new
- figures/lattice_halfcut_y0_cycle3_blended.png  <- domain_proposal/lattice_halfcut_y0_cycle3_blended.png
- figures/cycles_metrics_20261125_214409_197000_1.png  <- cycles_metrics_20261125_214409_197000_1.png
- figures/cycles_efficiency_20261125_214409_198000_1.png  <- cycles_efficiency_20261125_214409_198000_1.png
- reports/CYCLE3_REPORT.md  <- CYCLE3_REPORT.md
- reports/COMPARE_CYCLES_20261125_211851_042000_1.md  <- COMPARE_CYCLES_20261125_211851_042000_1.md
- reports/SF_REPORT_c2c3.md  <- SF_REPORT_c2c3.md

## cycle4_thick_skin
- results/bracket_opt_cycle4_new  <- bracket_opt_cycle4_new
- figures/bracket_opt_cycle4_new  <- contour_figs/bracket_opt_cycle4_new
- figures/cycle4_skin_preview.png  <- domain_proposal/cycle4_skin_preview.png
- figures/lattice_halfcut_y0_cycle4_blended.png  <- domain_proposal/lattice_halfcut_y0_cycle4_blended.png
- figures/cycles_metrics.png  <- cycles_metrics.png
- figures/cycles_efficiency.png  <- cycles_efficiency.png
- reports/COMPARE_CYCLES.md  <- COMPARE_CYCLES.md
- reports/COMPARE_CYCLES_20261125_214409_201000_1.md  <- COMPARE_CYCLES_20261125_214409_201000_1.md
- reports/SF_REPORT.md  <- SF_REPORT.md

## cycle5_voxel_submodel
- results/cycle5_sub.inp, cycle5_sub.odb, cycle5_sub_stats.json
- figures/sub_mises_iso.png, sub_mises_cutY0.png, sub_lattice_mises_iso.png, sub_lattice_mises_cutY0.png, cycle5_submodel_stress_dist.png
- reports/CYCLE5_SUBMODEL.md

## cycle6_pbc_aniso
- results/bracket_opt_cycle6_pbc_aniso_new  <- bracket_opt_cycle6_pbc_aniso_new (PBC cubic aniso, skin +1.0 mm)

## cycle6b_pbc_skin15
- results/bracket_opt_cycle6b_pbc_skin15_new  <- bracket_opt_cycle6b_pbc_skin15_new (PBC cubic aniso, skin +1.5 mm)
- figures/cycles_metrics.png, cycles_efficiency.png, full_project_comparison.png, pbc_elasticity_summary.png, cycle5_submodel_stress_dist.png, cycle6b_skin_preview.png, lattice_halfcut_y0_cycle6b_blended.png, mises_iso.png, core_mises_cutY0.png, EXTREMES.md
- reports/CYCLE5_CYCLE6_COMPARISON_REPORT.md
- reports/SF_REPORT.md
- reports/COMPARE_CYCLES.md  <- COMPARE_CYCLES.md


## Added 2026-11-26
- cycle6_pbc_aniso, cycle6b_pbc_skin15: made by another session overnight (2026-11-25 22:37–23:52). **6b = +1.5 mm skin + periodic-BC anisotropy: 0.2864 kg, 7,946 N/mm, core min SF 1.670, 0 elements < 1.65 (best design).** Report: cycle6b_pbc_skin15/reports/CYCLE5_CYCLE6_COMPARISON_REPORT.md
- cycle6_aniso_G, cycle7_shear_aware: this session (2026-11-26). Both re-optimized the +1.0 mm design with anisotropic G; the per-element rules degraded it (final core SF 1.10 / 1.38). iter0 (the cycle-4 design, anisotropic) = 1.424.
- overview/: SHEET_lattice_halfcut_all_cycles.png, SHEET_core_mesh_all_cycles.png
