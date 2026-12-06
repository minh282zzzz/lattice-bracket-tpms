# -*- coding: utf-8 -*-
"""Generate 2x2 comparison figure comparing Graded Diamond (L=10.0, h=0.45) against
C8 Uniform Diamond (h=0.45 & h=0.35), Stage 1 C6b, and Fusion M6 solid TO.
"""
import json
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond'
RES_JSON = os.path.join(OUT_DIR, 'graded_diamond_results.json')
OUT_PNG = os.path.join(OUT_DIR, 'figures', 'fig_graded_vs_c8.png')

r = json.load(open(RES_JSON, 'r'))

labels = [
    'Fusion M6\n(Solid TO)',
    'Stage 1 C6b\n(+1.5mm skin)',
    'C8 Diamond\n(h=0.45 unif.)',
    'C8 Diamond\n(h=0.35 unif.)',
    'Graded Dia.\n(L=10, h=0.45)',
]
mass = [0.2443, 0.2864, 0.2731, 0.2736, r['mass_full_kg']]
stiffness = [None, 7946.0, 6898.0, 6975.0, r['stiffness_N_per_mm']]
spec_k = [None if k is None else k / m for k, m in zip(stiffness, mass)]
sf_p999 = [1.516, 1.670, 1.627, 1.720, r['lattice']['SF_p999']]
sf_raw = [1.516, 1.670, 1.228, 1.265, r['lattice']['SF_raw']]

colors = ['#64748B', '#047857', '#93C5FD', '#2563EB', '#0D7490']

fig, axes = plt.subplots(2, 2, figsize=(12.2, 7.6), dpi=180)
fig.patch.set_facecolor('#F8F9FB')

# Panel 1: Total Mass
ax = axes[0, 0]
ax.set_facecolor('#FFFFFF')
bars = ax.bar(labels, mass, color=colors, edgecolor='#1F2937', lw=0.6, width=0.58)
ax.set_title('Total Bracket Mass (kg)', fontsize=11, fontweight='bold', color='#142A4F')
ax.set_ylabel('Mass (kg)', fontsize=9.5)
ax.set_ylim(0, 0.34)
ax.grid(axis='y', ls=':', alpha=0.5)
for b in bars:
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.006, f'{b.get_height():.4f}', ha='center', va='bottom', fontsize=8.5, fontweight='bold')

# Panel 2: Bracket Stiffness k (N/mm)
ax = axes[0, 1]
ax.set_facecolor('#FFFFFF')
k_lbls = labels[1:]
k_vals = stiffness[1:]
k_cols = colors[1:]
bars = ax.bar(k_lbls, k_vals, color=k_cols, edgecolor='#1F2937', lw=0.6, width=0.55)
ax.set_title('Bracket Stiffness k (N/mm)', fontsize=11, fontweight='bold', color='#142A4F')
ax.set_ylabel('k (N/mm)', fontsize=9.5)
ax.set_ylim(5500, 8600)
ax.grid(axis='y', ls=':', alpha=0.5)
for b in bars:
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 60, f'{b.get_height():,.0f}', ha='center', va='bottom', fontsize=8.5, fontweight='bold')

# Panel 3: Specific Stiffness k / m (N/mm/kg)
ax = axes[1, 0]
ax.set_facecolor('#FFFFFF')
sk_vals = spec_k[1:]
bars = ax.bar(k_lbls, sk_vals, color=k_cols, edgecolor='#1F2937', lw=0.6, width=0.55)
ax.set_title('Specific Stiffness k / m (N/mm/kg)', fontsize=11, fontweight='bold', color='#142A4F')
ax.set_ylabel('k / m (N/mm/kg)', fontsize=9.5)
ax.set_ylim(21000, 30000)
ax.grid(axis='y', ls=':', alpha=0.5)
for b in bars:
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 180, f'{b.get_height():,.0f}', ha='center', va='bottom', fontsize=8.5, fontweight='bold')

# Panel 4: Lattice SF_p99.9 & SF_raw
ax = axes[1, 1]
ax.set_facecolor('#FFFFFF')
x = np.arange(len(labels))
w = 0.36
b1 = ax.bar(x - w / 2, sf_p999, width=w, color='#0D7490', edgecolor='#1F2937', lw=0.5, label='SF_p99.9 (Design Metric)')
b2 = ax.bar(x + w / 2, sf_raw, width=w, color='#F59E0B', edgecolor='#1F2937', lw=0.5, label='SF_raw (Single Voxel Peak)')
ax.axhline(1.5, color='#B91C1C', ls='--', lw=1.2, label='Target SF = 1.50')
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=8.5)
ax.set_title('Core Safety Factor Comparison', fontsize=11, fontweight='bold', color='#142A4F')
ax.set_ylabel('Safety Factor SF', fontsize=9.5)
ax.set_ylim(0, 2.65)
ax.grid(axis='y', ls=':', alpha=0.5)
ax.legend(loc='upper left', ncol=2, fontsize=7.6)
for b in list(b1) + list(b2):
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.03, f'{b.get_height():.2f}', ha='center', va='bottom', fontsize=7.6)

for ax_i in axes.flat:
    ax_i.tick_params(axis='x', labelsize=8.3)

fig.suptitle(
    f"Graded Explicit Diamond (L = 10 mm, ρ ∈ [0.20, 0.36], h = 0.45 mm) vs. Uniform C8 & Stage 1 C6b",
    fontsize=12.5, fontweight='bold', color='#142A4F', y=0.98,
)
plt.tight_layout(rect=[0, 0, 1, 0.94])
plt.savefig(OUT_PNG, dpi=180)
print('Saved', OUT_PNG)
