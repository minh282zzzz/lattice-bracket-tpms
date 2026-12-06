# -*- coding: utf-8 -*-
"""Generate clean 300-DPI charts replacing legacy cycle-labeled / Fusion-labeled plots:
1) fig_homog_design_progression.png (S1..S9 homogenized progression, no C1..C7/C6b labels)
2) fig_skin_mesh_convergence.png (Abaqus solid-skin mesh convergence + quality progression, no Fusion)
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

OUT_DIR = os.path.join(
    os.environ.get('LATTICE_PROJECT_ROOT', os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))),
    'cycles', 'cycle_final_20261202', '02_Figures')
os.makedirs(OUT_DIR, exist_ok=True)


def make_homog_progression():
    labels = ['S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9']
    x = np.arange(len(labels))
    mass = [0.2797, 0.2796, 0.2788, 0.2760, 0.2821, 0.2806, 0.2808, 0.2864, 0.2809]
    stiff = [6280, 7211, 7239, 7171, 7687, 7392, 7428, 7946, 7450]
    sf = [1.317, 1.317, 1.327, 1.267, 1.401, 1.102, 1.197, 1.670, 1.383]
    lt = [38, 38, 38, 37, 2, 165, 230, 0, 53]
    colors = ['#64748B' if lb != 'S8' else '#DC2626' for lb in labels]

    fig, axes = plt.subplots(2, 2, figsize=(11.5, 6.8), dpi=300, facecolor='white')
    fig.suptitle('Homogenized Core Optimization & Local Skin-Thickening Progression (S1–S9)',
                 fontsize=12.0, fontweight='bold', color='#0F172A', y=0.98)

    # Mass
    ax = axes[0, 0]
    ax.bar(x, mass, color=colors, width=0.62)
    ax.set_ylim(0.270, 0.290)
    ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_title('Total Mass (kg)', fontsize=10.0, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)

    # Stiffness
    ax = axes[0, 1]
    ax.bar(x, stiff, color=colors, width=0.62)
    ax.set_ylim(0, 8600)
    ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_title('Bearing-Bore Stiffness k (N/mm)', fontsize=10.0, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)

    # Core min SF
    ax = axes[1, 0]
    ax.bar(x, sf, color=colors, width=0.62)
    ax.axhline(1.50, color='#0F172A', linestyle='--', linewidth=1.2, label='Aerospace target (1.50)')
    ax.axhline(1.65, color='#DC2626', linestyle=':', linewidth=1.2, label='Optimizer target (1.65)')
    ax.set_ylim(0, 1.85)
    ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_title('Core Minimum Safety Factor', fontsize=10.0, fontweight='bold')
    ax.legend(fontsize=7.8, loc='lower right', frameon=True)
    ax.grid(axis='y', alpha=0.3)

    # Critical elements
    ax = axes[1, 1]
    ax.bar(x, lt, color=colors, width=0.62)
    ax.set_ylim(0, 250)
    ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_title('Core Elements Below SF = 1.65', fontsize=10.0, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)

    fig.tight_layout(rect=[0, 0, 1, 0.95])
    out = os.path.join(OUT_DIR, 'fig_homog_design_progression.png')
    fig.savefig(out, dpi=300, facecolor='white')
    plt.close(fig)
    print('Saved:', out)


def make_skin_convergence():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.4), dpi=300, facecolor='white')

    # Panel (a): Abaqus solid-skin convergence
    elems_k = [189, 396, 630]
    p999 = [412.0, 408.7, 398.3]
    raw_max = [1072.0, 557.0, 736.0]
    labels = ['1.6 mm', '1.25 mm', '1.25+0.5 mm local']

    ax1.plot(elems_k, p999, 'o-', color='#1D4ED8', linewidth=2.0, markersize=6, label='Skin p99.9 (converged)')
    ax1.plot(elems_k, raw_max, 's--', color='#EA580C', linewidth=1.8, markersize=6, label='Skin raw max (singular)')
    for xi, yi, lb in zip(elems_k, p999, labels):
        ax1.annotate(lb, (xi, yi), textcoords='offset points', xytext=(0, 8), ha='center', fontsize=8.0, color='#0F172A')
    ax1.set_title('Abaqus Solid-Skin Mesh Convergence Study', fontsize=10.5, fontweight='bold')
    ax1.set_xlabel('C3D10 Elements (thousands)', fontsize=9.2)
    ax1.set_ylabel('Von Mises Stress (MPa)', fontsize=9.2)
    ax1.set_xlim(150, 700)
    ax1.set_ylim(340, 1140)
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=8.2, loc='upper right')

    # Panel (b): Skin mesh quality variants
    variants = [
        'Free filled-solid (initial)',
        'Fine fillets R0.25',
        'Sliver merge only',
        'Rounds as lines',
        'Rounds + sliver merge',
        'Partition ±5 mm (cut)',
        'Symmetric ±6 mm (uniform)',
        'Mixed de-fillet (205k)',
        'skin_v2_lite (326k, 0 neg Jac)'
    ]
    poor_counts = [232, 386, 175, 112, 102, 2036, 96, 52, 0]
    y = np.arange(len(variants))
    bar_colors = ['#64748B'] * (len(variants) - 1) + ['#0F766E']
    bars = ax2.barh(y, poor_counts, color=bar_colors, height=0.62)
    ax2.set_yticks(y)
    ax2.set_yticklabels(variants, fontsize=8.0)
    ax2.set_title('Skin C3D10 Poor / Non-Positive Elements', fontsize=10.5, fontweight='bold')
    ax2.set_xlabel('Count of Poor / Bad Elements', fontsize=9.2)
    ax2.set_xlim(0, 2350)
    ax2.grid(axis='x', alpha=0.3)
    for bi, val in enumerate(poor_counts):
        lbl = '0 (5.86M checks)' if val == 0 else str(val)
        ax2.text(val + 30, bi, lbl, va='center', fontsize=7.8,
                 fontweight='bold' if val == 0 else 'normal',
                 color='#0F766E' if val == 0 else '#334155')

    fig.tight_layout()
    out = os.path.join(OUT_DIR, 'fig_skin_mesh_convergence.png')
    fig.savefig(out, dpi=300, facecolor='white')
    plt.close(fig)
    print('Saved:', out)


if __name__ == '__main__':
    make_homog_progression()
    make_skin_convergence()
