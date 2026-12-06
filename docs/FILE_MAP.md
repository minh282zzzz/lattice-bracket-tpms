# File map (original name -> repository name)

| Original | Repository |
|---|---|
| `<project>\build_skin_mesh.py` | `src/01_geometry_skin_mesh/build_skin_mesh_baseline.py` |
| `<project>\cycles\cycle_final_20261202\03_Skin_Mesh\build_skin_mesh_v2_lite.py` | `src/01_geometry_skin_mesh/build_skin_mesh_refined.py` |
| `<project>\cycles\cycle_graded_diamond_verification_20261202\p1_skin_mesh\verify_c3d10_jacobian.py` | `src/01_geometry_skin_mesh/check_c3d10_jacobians.py` |
| `<project>\check_step_geometry.py` | `src/01_geometry_skin_mesh/check_cad_geometry.py` |
| `<project>\rve_check\tpms_rve_mesher2.js` | `src/02_rve_homogenization/generate_rve_uniaxial_shear.js` |
| `<project>\rve_check\tpms_rve_mesher3.js` | `src/02_rve_homogenization/generate_rve_kubc.js` |
| `<project>\rve_check\tpms_rve_mesher_pbc.js` | `src/02_rve_homogenization/generate_rve_periodic.js` |
| `<project>\rve_check\rve_strength.py` | `src/02_rve_homogenization/extract_rve_strength.py` |
| `<project>\rve_check\rve_sweep_summary.py` | `src/02_rve_homogenization/summarize_rve_sweep.py` |
| `<project>\rve_pbc\summarize_pbc.py` | `src/02_rve_homogenization/summarize_periodic_rve.py` |
| `<project>\rve_pbc\extract_pbc_nu.py` | `src/02_rve_homogenization/extract_periodic_poisson.py` |
| `<project>\run_bracket_opt_latticeonly.py` | `src/03_homogenized_optimization/optimize_core_01_density_ladder.py` |
| `<project>\run_bracket_opt_cycle2.py` | `src/03_homogenized_optimization/optimize_core_02_multi_type.py` |
| `<project>\run_bracket_opt_cycle3.py` | `src/03_homogenized_optimization/optimize_core_03_merit_rule.py` |
| `<project>\run_bracket_opt_cycle4.py` | `src/03_homogenized_optimization/optimize_core_04_thick_skin.py` |
| `<project>\run_bracket_opt_cycle6.py` | `src/03_homogenized_optimization/optimize_core_05_anisotropic.py` |
| `<project>\run_bracket_opt_cycle7.py` | `src/03_homogenized_optimization/optimize_core_06_shear_aware.py` |
| `<project>\voxel_submodel.py` | `src/03_homogenized_optimization/check_homogenized_by_voxel_submodel.py` |
| `<project>\build_cycle8_model.py` | `src/04_explicit_lattice_model/build_lattice_model_uniform_L8.py` |
| `<project>\cycles\cycle_final_20261202\04_Simulations_Tier1\build_tier1_matrix.py` | `src/04_explicit_lattice_model/build_lattice_model_matrix_L10.py` |
| `<project>\cycles\cycle_final_20261202\04_Simulations_Tier1\run_tier1_sequential.py` | `src/04_explicit_lattice_model/run_matrix_L10.py` |
| `<project>\run_cycle8_all.sh` | `src/04_explicit_lattice_model/run_matrix_L8.sh` |
| `<project>\post_cycle8.py` | `src/05_postprocessing/extract_results_L8.py` |
| `<project>\cycles\cycle_graded_diamond_verification_20261202\post_verify.py` | `src/05_postprocessing/extract_results_L10.py` |
| `<project>\check_cycle8_distortion.py` | `src/05_postprocessing/check_distorted_elements.py` |
| `<project>\make_cycle8_cae.py` | `src/05_postprocessing/assemble_cae_database.py` |
| `<project>\export_cycle8_stl.py` | `src/05_postprocessing/export_stl.py` |
| `<project>\cycles\cycle_final_20261202\05_Verification_Tier2\run_thinwall_bench.py` | `src/06_verification/benchmark_thinwall_cantilever.py` |
| `<project>\cycles\cycle_final_20261202\05_Verification_Tier2\run_submodels_h020.py` | `src/06_verification/solve_hotspot_submodels.py` |
| `<project>\cycles\cycle_final_20261202\05_Verification_Tier2\run_tier2_h035.py` | `src/06_verification/datacheck_fine_mesh.py` |
| `<project>\cycles\cycle_final_20261202\06_Printability\run_final_printability.py` | `src/07_printability/audit_printability_edt.py` |
| `<project>\plot_cycle8.py` | `src/08_figures/plot_contours_L8.py` |
| `<project>\plot_cycle8_cut.py` | `src/08_figures/plot_section_cuts_L8.py` |
| `<project>\cycles\cycle_final_20261202\02_Figures\render_odb_views.py` | `src/08_figures/render_odb_views.py` |
| `<project>\cycles\cycle_final_20261202\02_Figures\render_odb_minmax_halfcut.py` | `src/08_figures/render_odb_minmax_sections.py` |
| `<project>\cycles\cycle_final_20261202\02_Figures\plot_final_charts.py` | `src/08_figures/plot_result_charts.py` |
| `<project>\cycles\cycle_final_20261202\02_Figures\plot_pbc_anisotropy_clean.py` | `src/08_figures/plot_rve_anisotropy.py` |
| `<project>\cycles\cycle_final_20261202\02_Figures\plot_tpms_unit_cubes.py` | `src/08_figures/plot_tpms_unit_cells.py` |
| `<project>\cycles\cycle_final_20261202\02_Figures\plot_architecture_diagrams.py` | `src/08_figures/plot_workflow_diagrams.py` |
| `<project>\cycles\cycle_final_20261202\02_Figures\plot_clean_history_and_mesh.py` | `src/08_figures/plot_design_history_and_mesh.py` |
| `<sim-pipeline>\simpipe.py` | `src/09_pipeline/job_queue.py` |
| `<sim-pipeline>\sim_lane.sh` | `src/09_pipeline/job_lane.sh` |
| `<sim-pipeline>\abaqus_preflight.py` | `src/09_pipeline/estimate_job_resources.py` |
| `<sim-pipeline>\results_dashboard.py` | `src/09_pipeline/build_results_dashboard.py` |

## Homogenized Optimizer Lineage (`src/03_homogenized_optimization/`)

The six `optimize_core_01..06*.py` scripts are progressive stage-1 snapshot iterations preserved for design provenance rather than independent reusable libraries:

1. `optimize_core_01_density_ladder.py` (`S1` baseline): lattice-only density ladder optimization.
2. `optimize_core_02_multi_type.py` (`S2/S3`): multi-TPMS selection per zone without stress-state merit weighting.
3. `optimize_core_03_merit_rule.py` (`S4`): adds principal-stress merit-rule selection (`alpha = 0.69` axial / `0.45` shear threshold).
4. `optimize_core_04_thick_skin.py` (`S5`): pairs homogenized core updates with thicker/reinforced shell zones.
5. `optimize_core_05_anisotropic.py` (`S6/S7`): incorporates anisotropic homogenized RVE constitutive properties.
6. `optimize_core_06_shear_aware.py` (`S8/S9`): adds shear-aware yield/merit gating for final stage-1 converged zoning.
