# -*- coding: utf-8 -*-
"""Generate 3 updated, crisp 300-DPI architecture & algorithm pipeline diagrams for the
rewritten Final Cycle report, integrating all 9 algorithm groups from LatticeOpt_20261125
and exact Final Cycle (cycle_final_20261202) verified numbers.
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT_DIR = os.path.join(
    os.environ.get('LATTICE_PROJECT_ROOT', os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))),
    'cycles', 'cycle_final_20261202', '02_Figures')
os.makedirs(OUT_DIR, exist_ok=True)


def draw_card(ax, x, y, w, h, title, body_lines, hdr_color, bg_color='#F8FAFC', border_color=None,
              title_fs=9.0, body_fs=7.6, hdr_h=0.52):
    if border_color is None:
        border_color = hdr_color
    box = FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.04,rounding_size=0.14',
                         facecolor=bg_color, edgecolor=border_color, linewidth=1.6, zorder=2)
    ax.add_patch(box)
    hdr = FancyBboxPatch((x, y + h - hdr_h), w, hdr_h, boxstyle='round,pad=0.04,rounding_size=0.12',
                         facecolor=hdr_color, edgecolor=hdr_color, linewidth=1.0, zorder=3)
    ax.add_patch(hdr)
    ax.text(x + 0.16, y + h - hdr_h / 2.0, title, color='white', fontsize=title_fs,
            fontweight='bold', va='center', ha='left', zorder=4)
    text_str = '\n'.join(body_lines)
    ax.text(x + w / 2.0, y + (h - hdr_h) / 2.0, text_str, color='#0F172A', fontsize=body_fs,
            va='center', ha='center', linespacing=1.42, zorder=4)


def arrow(ax, x1, y1, x2, y2, color='#334155', lw=1.7):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='-|>,head_length=0.65,head_width=0.35',
                                color=color, lw=lw), zorder=5)


def make_master_architecture():
    fig, ax = plt.subplots(figsize=(14.0, 7.1), dpi=300, facecolor='white')
    ax.set_xlim(0, 14.0)
    ax.set_ylim(0, 7.4)
    ax.axis('off')

    ax.text(7.0, 7.12, 'End-to-End Computational Architecture: Nine Modular Engineering Algorithms',
            ha='center', va='center', fontsize=11.4, fontweight='bold', color='#0F172A')

    # Row 1
    draw_card(ax, 0.30, 4.45, 4.18, 2.25, '1. RVE & 3D PBC Homogenization', [
        'generate_rve_periodic.js | rve_builder.py',
        '• 3D *Equation PBC + virtual nodes RPX/RPY/RPZ',
        '• Extract E*, G13, nu_zx, Zener A, first-yield sy*',
        '• Gibson-Ashby power-law fits (5 TPMS families)'
    ], hdr_color='#1E3A8A', bg_color='#EFF6FF', title_fs=8.2, body_fs=6.9)

    draw_card(ax, 4.91, 4.45, 4.18, 2.25, '2. Automated Closed-Loop Stress Optimizer', [
        'optimize_core_06_shear_aware.py (Closed-Loop Opt)',
        '• 186k–195k C3D10 + Merit Rule (α = 0.69/0.45)',
        '• O(N) 2.5 mm Halo + +1.5 mm Local Skin',
        '• Auto-resume (.sta), sanity gate, hysteresis'
    ], hdr_color='#1D4ED8', bg_color='#EFF6FF', title_fs=8.2, body_fs=6.9)

    draw_card(ax, 9.52, 4.45, 4.18, 2.25, '3–5. Principal Stress, Domains & Blending', [
        'principal_dirs.py | make_domain_proposal.py',
        '• Pure-Python 3×3 Jacobi eigensolver (1e-13)',
        '• Classify 76,019 core tets -> D1..D4 zones',
        '• blend_lattice_field.py (Gaussian σ = 2.0 mm)'
    ], hdr_color='#0369A1', bg_color='#F0F9FF', title_fs=8.2, body_fs=6.9)

    # Row 2
    draw_card(ax, 0.30, 1.80, 4.18, 2.25, '6. Multi-Scale Global-to-Local Submodeling', [
        'check_homogenized_by_voxel_submodel.py | solve_hotspot_submodels.py',
        '• Hot box h = 0.15 mm & h = 0.20 mm submodels',
        '• Trilinear global U interpolation on cut faces',
        '• Audits C3D8 vs C3D8I (< 1.67%) + 27 beams'
    ], hdr_color='#0F766E', bg_color='#F0FDFA', title_fs=8.2, body_fs=6.9)

    draw_card(ax, 4.91, 1.80, 4.18, 2.25, '7. Defect-Free Symmetric Skin Meshing', [
        'build_skin_mesh_clean.py -> _v2_lite.py',
        '• Hollow Boolean cut (47,635 mm³) + 64 cells',
        '• Mixed R≤0.30 de-fillet (27 faces) + mid-relax',
        '• 325,816 C3D10 mirror (0/5.86M neg 18-pt Jac)'
    ], hdr_color='#4338CA', bg_color='#EEF2FF', title_fs=8.2, body_fs=6.9)

    draw_card(ax, 9.52, 1.80, 4.18, 2.25, '8. Explicit Graded TPMS Voxel Mesher', [
        'build_graded_diamond.py -> build_lattice_model_matrix_L10.py',
        '• y=0 grid + barycentric mask (622,602 cav vox)',
        '• C1 cosine SDF (24->36%) + Inv-CDF + Method 1',
        '• 8-shift C3D8 (Q=1.0) + exact tri-tree *Tie'
    ], hdr_color='#3730A3', bg_color='#EEF2FF', title_fs=8.2, body_fs=6.9)

    # Bottom Banner (Module 9)
    draw_card(ax, 0.30, 0.20, 13.40, 1.22, '9. Automated Preflight, Queue, Quality Audit, 3D EDT & STL Guardrails', [
        'estimate_job_resources.py | job_queue.py | check_c3d10_jacobians.py | run_matrix_L10.py | audit_printability_edt.py | export_stl.py',
        'Streaming .inp DOF/scratch preflight (<1.5× guard) -> Free-disk gate -> Sequential Abaqus/Standard 2022 ITERATIVE (4 CPUs, 13 GB cap)',
        '-> Auto cleanup (12 transient extensions) -> Exact ΣRF/ΣM equilibrium (<6.8e-9), SF_raw/SF_p99.9, 3D EDT walls & twin channels, Binary STL'
    ], hdr_color='#1E293B', bg_color='#F8FAFC', title_fs=8.4, body_fs=7.1, hdr_h=0.40)

    # Arrows
    arrow(ax, 4.52, 5.58, 4.87, 5.58)
    arrow(ax, 9.13, 5.58, 9.48, 5.58)
    arrow(ax, 4.91, 4.55, 3.55, 4.09)
    arrow(ax, 11.61, 4.41, 11.61, 4.09)
    arrow(ax, 9.13, 2.92, 9.48, 2.92)
    arrow(ax, 2.39, 1.76, 2.39, 1.46)
    arrow(ax, 7.00, 1.76, 7.00, 1.46)
    arrow(ax, 11.61, 1.76, 11.61, 1.46)

    out = os.path.join(OUT_DIR, 'fig_final_master_architecture.png')
    fig.savefig(out, dpi=300, facecolor='white', bbox_inches='tight', pad_inches=0.08)
    plt.close(fig)
    print('Saved:', out)


def make_voxel_pipeline():
    fig, ax = plt.subplots(figsize=(13.2, 5.4), dpi=300, facecolor='white')
    ax.set_xlim(0, 13.6)
    ax.set_ylim(0, 5.7)
    ax.axis('off')

    ax.text(6.8, 5.42, 'Six-Stage Explicit Graded TPMS Voxel Meshing Pipeline with Method 1 Skin-Anchored Connectivity',
            ha='center', va='center', fontsize=11.4, fontweight='bold', color='#0F172A')

    # Top row (Stages 1 -> 2 -> 3)
    draw_card(ax, 0.35, 3.00, 3.95, 2.05, 'Stage 1: Symmetry-Aligned Grid', [
        'y = 0 plane locked to grid nodes',
        'h = 0.45 mm uniform cubic grid',
        '1-voxel bbox padding around cavity',
        'Uniform centroids p_ijk'
    ], hdr_color='#1E3A8A', bg_color='#EFF6FF', body_fs=8.0)

    draw_card(ax, 4.82, 3.00, 3.95, 2.05, 'Stage 2: Barycentric Rasterization', [
        'Local bbox per tet in core_tets.npy',
        'q = T_e^(-1) (p - v_0)  (94,634 tets)',
        'Simplex mask M_in (tol ε = 1e-6)',
        '622,602 cavity voxels (6,806 ring)'
    ], hdr_color='#1D4ED8', bg_color='#EFF6FF', body_fs=8.0)

    draw_card(ax, 9.30, 3.00, 3.95, 2.05, 'Stage 3: Graded TPMS & Inv-CDF', [
        '5 TPMS f(Kp) (L = 10.0 mm)',
        'C1 cosine SDF ρ(x,z) ∈ [0.24, 0.36]',
        '400k empirical inverse CDF t(ρ)',
        'Raw mask |f| ≤ t_ijk (t_min ≥ 0.64 mm)'
    ], hdr_color='#0369A1', bg_color='#F0F9FF', body_fs=8.0)

    # Bottom row (Stages 6 <- 5 <- 4)
    draw_card(ax, 9.30, 0.35, 3.95, 2.05, 'Stage 4: Method 1 Skin-Anchored Filter', [
        '6-neighbor face labeling (|Δi|+|Δj|+|Δk|=1)',
        'Keep clusters: N_vox ≥ 20 & N_bnd ≥ 3',
        'Restores ring fill: 34–57% -> 99.9–100%',
        'Graded: 162,335 voxels (0.04% dropped)'
    ], hdr_color='#0F766E', bg_color='#F0FDFA', body_fs=8.0)

    draw_card(ax, 4.82, 0.35, 3.95, 2.05, 'Stage 5: Vectorized C3D8 Assembly', [
        '8-shift boolean OR corner deduplication',
        'Contiguous node IDs (OFFSET = 10^7)',
        'Right-handed Abaqus C3D8 connectivity',
        'Perfect cubes: Q=1.0, det(J)=(h/2)³>0'
    ], hdr_color='#4338CA', bg_color='#EEF2FF', body_fs=8.0)

    draw_card(ax, 0.35, 0.35, 3.95, 2.05, 'Stage 6: Exact Triangle-Tree *Tie', [
        'cKDTree + exact point-to-triangle distance',
        'to SKIN_INNER (27,956 inner facets)',
        'δ_tie = 0.60 mm, *Tie adjust=NO (Q=1.0)',
        '0 untied cavity-boundary nodes (17/17)'
    ], hdr_color='#1E293B', bg_color='#F8FAFC', body_fs=8.0)

    arrow(ax, 4.34, 4.02, 4.78, 4.02)
    arrow(ax, 8.81, 4.02, 9.26, 4.02)
    arrow(ax, 11.27, 2.96, 11.27, 2.44)
    arrow(ax, 9.26, 1.38, 8.81, 1.38)
    arrow(ax, 4.78, 1.38, 4.34, 1.38)

    out = os.path.join(OUT_DIR, 'fig_final_voxel_pipeline.png')
    fig.savefig(out, dpi=300, facecolor='white', bbox_inches='tight', pad_inches=0.08)
    plt.close(fig)
    print('Saved:', out)


def make_auto_loops():
    fig, ax = plt.subplots(figsize=(13.4, 6.2), dpi=300, facecolor='white')
    ax.set_xlim(0, 13.8)
    ax.set_ylim(0, 6.5)
    ax.axis('off')

    ax.text(6.9, 6.22, 'Automated Subsystems: Closed-Loop Stress Optimizer (A) & Disk-Safe Verification Runner (B)',
            ha='center', va='center', fontsize=11.0, fontweight='bold', color='#0F172A')

    # Outer panel frames
    pA = FancyBboxPatch((0.30, 0.25), 6.35, 5.65, boxstyle='round,pad=0.04,rounding_size=0.16',
                        facecolor='#F8FAFC', edgecolor='#1E3A8A', linewidth=1.7, zorder=1)
    pB = FancyBboxPatch((7.15, 0.25), 6.35, 5.65, boxstyle='round,pad=0.04,rounding_size=0.16',
                        facecolor='#F8FAFC', edgecolor='#0F766E', linewidth=1.7, zorder=1)
    ax.add_patch(pA)
    ax.add_patch(pB)
    ax.text(3.475, 5.68, 'Panel A: Closed-Loop Optimizer (optimize_core_06_shear_aware.py)',
            ha='center', va='center', fontsize=8.4, fontweight='bold', color='#1E3A8A', zorder=2)
    ax.text(10.325, 5.68, 'Panel B: Disk-Safe Pipeline & Audits (job_queue.py / run_tier1)',
            ha='center', va='center', fontsize=8.4, fontweight='bold', color='#0F766E', zorder=2)

    # Panel A cards (shifted right for clean loopback arrow lane)
    draw_card(ax, 0.92, 4.35, 5.45, 1.08, 'A1. Auto-Resume, Sanity Gate & Auto BC Detection', [
        'Check .sta COMPLETE -> skip solved | Sanity test GYR_040 ≠ GYR_025',
        'Geometric coordinate scan asserts ≥50 bolt/ring nodes before ENCASTRE'
    ], hdr_color='#1D4ED8', bg_color='white', title_fs=8.0, body_fs=6.8, hdr_h=0.38)

    draw_card(ax, 0.92, 3.05, 5.45, 1.08, 'A2. Abaqus/Standard Solve & Gauss-Max Stress Extraction', [
        'Submit Abaqus 4-CPU job -> waitForCompletion()',
        'Extract Gauss-max von Mises on CORE_E & SHELL_E + stiffness k'
    ], hdr_color='#1D4ED8', bg_color='white', title_fs=8.0, body_fs=6.8, hdr_h=0.38)

    draw_card(ax, 0.92, 1.75, 5.45, 1.08, 'A3. O(N) Spatial-Hash Halo & Shear-Aware Merit Update', [
        'hot_set = {SF < 1.65} + 2.5 mm halo; hysteresis demote SF > 3.63',
        'SF_hat(c) = sy_c / [vm · max(Ec/E0, Gc/G0)^α], α = 0.69 / 0.45'
    ], hdr_color='#1D4ED8', bg_color='white', title_fs=8.0, body_fs=6.8, hdr_h=0.38)

    draw_card(ax, 0.92, 0.45, 5.45, 1.08, 'A4. Hard Invariant Assertion & Convergence Exit', [
        'Assert TI64 confined strictly to local thickened SKIN_ADD set',
        'Stop if n_changed == 0 or iter == 6 -> export opt_history & zones'
    ], hdr_color='#1E3A8A', bg_color='white', title_fs=8.0, body_fs=6.8, hdr_h=0.38)

    arrow(ax, 3.645, 4.31, 3.645, 4.17, color='#1D4ED8')
    arrow(ax, 3.645, 3.01, 3.645, 2.87, color='#1D4ED8')
    arrow(ax, 3.645, 1.71, 3.645, 1.57, color='#1D4ED8')
    # Clean loopback arrow in dedicated left lane
    ax.annotate('', xy=(0.88, 3.60), xytext=(0.88, 1.00),
                arrowprops=dict(arrowstyle='-|>,head_length=0.65,head_width=0.35',
                                connectionstyle='arc3,rad=-0.16', color='#DC2626', lw=1.7), zorder=5)
    ax.text(0.47, 2.30, 'Next Iter (n_changed > 0)', rotation=90, va='center', ha='center',
            fontsize=7.3, fontweight='bold', color='#DC2626')

    # Panel B cards
    draw_card(ax, 7.45, 4.35, 5.75, 1.08, 'B1. Zero-RAM Streaming Preflight & RAM Envelope Check', [
        'Stream parse .inp DOF -> power_fit(DOF) scratch & runtime forecast',
        'Block if free D: < 1.5× scratch; datacheck logs >13 GB RAM jobs'
    ], hdr_color='#0F766E', bg_color='white', title_fs=8.0, body_fs=6.8, hdr_h=0.38)

    draw_card(ax, 7.45, 3.05, 5.75, 1.08, 'B2. Serial Queue & Memory-Capped Execution', [
        'Free-disk gate (≥75/90 GB) -> sequential Abaqus ITERATIVE (13 GB)',
        'Scan .sta / .msg for COMPLETED SUCCESSFULLY & 0 ERROR MESSAGES'
    ], hdr_color='#0F766E', bg_color='white', title_fs=8.0, body_fs=6.8, hdr_h=0.38)

    draw_card(ax, 7.45, 1.75, 5.75, 1.08, 'B3. Surgical Scratch Cleanup', [
        'Purge 12 transient extensions (.prt .sim .stt .res .abq .pac .023 ...)',
        'Preserve .odb, .dat, .inp, .sta, .json intact (D: >100 GB free)'
    ], hdr_color='#0F766E', bg_color='white', title_fs=8.0, body_fs=6.8, hdr_h=0.38)

    draw_card(ax, 7.45, 0.45, 5.75, 1.08, 'B4. Automated Verification, 3D EDT & Binary STL Export', [
        'Assert ΣRF/ΣM err < 6.8e-9, 0 non-pos 18-pt Jac, 0 untied nodes',
        'Extract SF_raw/SF_p99.9/ELSE, 3D EDT printability & Binary STL'
    ], hdr_color='#115E59', bg_color='white', title_fs=8.0, body_fs=6.8, hdr_h=0.38)

    arrow(ax, 10.325, 4.31, 10.325, 4.17, color='#0F766E')
    arrow(ax, 10.325, 3.01, 10.325, 2.87, color='#0F766E')
    arrow(ax, 10.325, 1.71, 10.325, 1.57, color='#0F766E')

    out = os.path.join(OUT_DIR, 'fig_final_auto_loops.png')
    fig.savefig(out, dpi=300, facecolor='white', bbox_inches='tight', pad_inches=0.08)
    plt.close(fig)
    print('Saved:', out)


if __name__ == '__main__':
    make_master_architecture()
    make_voxel_pipeline()
    make_auto_loops()
