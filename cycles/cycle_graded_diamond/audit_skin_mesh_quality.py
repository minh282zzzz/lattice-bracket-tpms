# -*- coding: utf-8 -*-
"""Compute Nemade & Shikalgar (2020) mesh-quality metrics and histograms on C3D10 skin meshes:
  1. Element Quality (0-1, mean-ratio tet quality Q = 12*(3V)^(2/3) / sum(L_e^2))
  2. Aspect Ratio (L_max / L_min over 6 tet edges)
  3. Quadratic C3D10 Jacobian Ratio (det J max/min over 4 canonical Gauss points; asserts 100% det J > 0)

Compares new skin_mesh_clean (cycles/cycle_graded_diamond/skin_mesh_clean/skin_mesh.inp)
against baseline C8 skin_mesh_part (cycles/cycle8_real_lattice/skin_mesh_part/skin_mesh.inp).
"""
import json
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

INP_CLEAN = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond\skin_mesh_clean\skin_mesh.inp'
INP_BASE = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle8_real_lattice\skin_mesh_part\skin_mesh.inp'
OUT_JSON = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond\skin_mesh_clean\mesh_quality_metrics.json'
OUT_PNG = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond\figures\fig_skin_mesh_quality_histograms.png'

os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)


def parse_skin_inp(path):
    nodes = {}
    elems = []
    mode = None
    with open(path, 'r') as fp:
        for ln in fp:
            s = ln.strip()
            if not s or s.startswith('**'):
                continue
            if s.startswith('*'):
                up = s.upper()
                if up.startswith('*NODE'):
                    mode = 'node'
                elif up.startswith('*ELEMENT'):
                    mode = 'elem'
                else:
                    mode = None
                continue
            parts = s.split(',')
            if mode == 'node':
                nodes[int(parts[0])] = (float(parts[1]), float(parts[2]), float(parts[3]))
            elif mode == 'elem':
                elems.append([int(x) for x in parts[1:]])
    max_id = max(nodes.keys())
    xyz = np.zeros((max_id + 1, 3), dtype=np.float64)
    for nid, c in nodes.items():
        xyz[nid] = c
    conn = np.array(elems, dtype=np.int64)
    return xyz, conn


def c3d10_dN_rst():
    """Return shape-function derivatives dN/d(r,s,t) of shape (4_gp, 10_nodes, 3)."""
    a = 0.5854101966249685
    b = 0.1381966011250105
    gps = [(a, b, b, b), (b, a, b, b), (b, b, a, b), (b, b, b, a)]
    # dL_m / d(r,s,t) for L = (1-r-s-t, r, s, t)
    dL = np.array([
        [-1.0, -1.0, -1.0],
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 1.0],
    ], dtype=np.float64)
    out = np.zeros((4, 10, 3), dtype=np.float64)
    pairs = [(0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3)]
    for g, L in enumerate(gps):
        for i in range(4):
            out[g, i, :] = (4.0 * L[i] - 1.0) * dL[i]
        for k, (i, j) in enumerate(pairs):
            out[g, 4 + k, :] = 4.0 * (L[i] * dL[j] + L[j] * dL[i])
    return out


def compute_metrics(path, name):
    xyz, conn = parse_skin_inp(path)
    p4 = xyz[conn[:, :4]]  # (N, 4, 3)
    # 6 edges between corner nodes 0..3
    edges = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    L_sq = np.stack([np.sum((p4[:, i, :] - p4[:, j, :]) ** 2, axis=1) for i, j in edges], axis=1)
    L = np.sqrt(L_sq)
    L_min = L.min(axis=1)
    L_max = L.max(axis=1)
    ar = L_max / L_min

    # Volume using corners 0..3
    v1 = p4[:, 1, :] - p4[:, 0, :]
    v2 = p4[:, 2, :] - p4[:, 0, :]
    v3 = p4[:, 3, :] - p4[:, 0, :]
    signed_vol6 = np.einsum('ij,ij->i', v1, np.cross(v2, v3))
    vol = np.abs(signed_vol6) / 6.0

    # Mean-ratio element quality (0..1; 1.0 for regular tet)
    eq = (12.0 * np.power(3.0 * vol, 2.0 / 3.0)) / np.sum(L_sq, axis=1)
    eq = np.clip(eq, 0.0, 1.0)

    # C3D10 quadratic 4-Gauss-point Jacobian determinants
    p10 = xyz[conn]  # (N, 10, 3)
    dN = c3d10_dN_rst()  # (4, 10, 3)
    dets = []
    for g in range(4):
        J = np.einsum('nai,aj->nij', p10, dN[g])  # (N, 3, 3)
        dets.append(np.linalg.det(J))
    dets = np.stack(dets, axis=1)  # (N, 4)
    neg_count = int(np.count_nonzero(dets <= 0.0))
    det_min = dets.min(axis=1)
    det_max = dets.max(axis=1)
    jr = det_max / np.maximum(det_min, 1e-18)

    stats = {
        'name': name,
        'elements': int(len(conn)),
        'nodes': int(len(np.unique(conn))),
        'negative_jacobian_elems': neg_count,
        'element_quality': {
            'min': round(float(eq.min()), 5),
            'p01': round(float(np.percentile(eq, 1)), 4),
            'p05': round(float(np.percentile(eq, 5)), 4),
            'mean': round(float(eq.mean()), 4),
            'median': round(float(np.median(eq)), 4),
            'max': round(float(eq.max()), 5),
            'pct_gt_0_50': round(float(np.mean(eq > 0.50) * 100.0), 3),
            'pct_gt_0_70': round(float(np.mean(eq > 0.70) * 100.0), 3),
        },
        'aspect_ratio': {
            'mean': round(float(ar.mean()), 4),
            'median': round(float(np.median(ar)), 4),
            'p95': round(float(np.percentile(ar, 95)), 4),
            'p99': round(float(np.percentile(ar, 99)), 4),
            'max': round(float(ar.max()), 3),
            'pct_lt_3_0': round(float(np.mean(ar < 3.0) * 100.0), 3),
            'pct_lt_5_0': round(float(np.mean(ar < 5.0) * 100.0), 3),
        },
        'jacobian_ratio': {
            'mean': round(float(jr.mean()), 4),
            'median': round(float(np.median(jr)), 4),
            'p95': round(float(np.percentile(jr, 95)), 4),
            'p99': round(float(np.percentile(jr, 99)), 4),
            'max': round(float(jr.max()), 3),
            'pct_lt_2_0': round(float(np.mean(jr < 2.0) * 100.0), 3),
        },
    }
    return stats, eq, ar, jr


s_base, eq_b, ar_b, jr_b = compute_metrics(INP_BASE, 'C8 skin_mesh_part')
s_clean, eq_c, ar_c, jr_c = compute_metrics(INP_CLEAN, 'New skin_mesh_clean')
assert s_clean['negative_jacobian_elems'] == 0, 'Negative Jacobian elements detected!'

out = {
    'benchmark_reference': 'Nemade & Shikalgar, IOSR-JMCE 17(2) pp. 44-48 (2020)',
    'lattice_c3d8_ideal': {'element_quality': 1.0, 'aspect_ratio': 1.0, 'jacobian_ratio': 1.0},
    'baseline_skin_mesh_part': s_base,
    'clean_skin_mesh_clean': s_clean,
}
json.dump(out, open(OUT_JSON, 'w'), indent=2)
print(json.dumps(out, indent=2))

# 3-panel histogram plot matching Nemade & Shikalgar (2020)
fig, axes = plt.subplots(1, 3, figsize=(14.0, 4.4), dpi=180)
fig.patch.set_facecolor('#F8F9FB')

# Panel 1: Element Quality (0-1)
ax = axes[0]
ax.set_facecolor('#FFFFFF')
bins_q = np.linspace(0.0, 1.0, 35)
ax.hist(eq_b, bins=bins_q, density=True, alpha=0.45, color='#64748B', edgecolor='#475569', lw=0.5,
        label=f"C8 skin_part (mean {s_base['element_quality']['mean']:.3f})")
ax.hist(eq_c, bins=bins_q, density=True, histtype='step', linewidth=2.0, color='#0D7490',
        label=f"Clean skin (mean {s_clean['element_quality']['mean']:.3f})")
ax.axvline(0.50, color='#D97706', ls='--', lw=1.1, label=f">0.50: {s_clean['element_quality']['pct_gt_0_50']:.1f} %")
ax.set_title('Element Quality (0–1, Higher Better)', fontsize=10.5, fontweight='bold', color='#142A4F')
ax.set_xlabel('Mean-ratio Tet Quality Q', fontsize=9.5)
ax.set_ylabel('Probability Density', fontsize=9.5)
ax.grid(True, ls=':', alpha=0.5)
ax.legend(loc='upper left', fontsize=8.0)

# Panel 2: Aspect Ratio (clipped 1-6 for legibility, note max in legend)
ax = axes[1]
ax.set_facecolor('#FFFFFF')
bins_ar = np.linspace(1.0, 6.0, 35)
ax.hist(np.clip(ar_b, 1.0, 6.0), bins=bins_ar, density=True, alpha=0.45, color='#64748B', edgecolor='#475569', lw=0.5,
        label=f"C8 skin_part (mean {s_base['aspect_ratio']['mean']:.2f})")
ax.hist(np.clip(ar_c, 1.0, 6.0), bins=bins_ar, density=True, histtype='step', linewidth=2.0, color='#142A4F',
        label=f"Clean skin (mean {s_clean['aspect_ratio']['mean']:.2f})")
ax.axvline(3.0, color='#D97706', ls='--', lw=1.1, label=f"<3.0: {s_clean['aspect_ratio']['pct_lt_3_0']:.1f} %")
ax.set_title('Aspect Ratio (Lower Better)', fontsize=10.5, fontweight='bold', color='#142A4F')
ax.set_xlabel('Aspect Ratio L_max / L_min (clipped @ 6)', fontsize=9.5)
ax.grid(True, ls=':', alpha=0.5)
ax.legend(loc='upper right', fontsize=8.0)

# Panel 3: Quadratic C3D10 Jacobian Ratio (1-2.5)
ax = axes[2]
ax.set_facecolor('#FFFFFF')
bins_jr = np.linspace(1.0, 2.2, 35)
ax.hist(np.clip(jr_b, 1.0, 2.2), bins=bins_jr, density=True, alpha=0.45, color='#64748B', edgecolor='#475569', lw=0.5,
        label=f"C8 skin_part (p99 {s_base['jacobian_ratio']['p99']:.2f})")
ax.hist(np.clip(jr_c, 1.0, 2.2), bins=bins_jr, density=True, histtype='step', linewidth=2.0, color='#047857',
        label=f"Clean skin (p99 {s_clean['jacobian_ratio']['p99']:.2f}, 0 inv.)")
ax.axvline(2.0, color='#B91C1C', ls='--', lw=1.1, label=f"<2.0: {s_clean['jacobian_ratio']['pct_lt_2_0']:.2f} %")
ax.set_title('C3D10 Jacobian Ratio (Lower Better)', fontsize=10.5, fontweight='bold', color='#142A4F')
ax.set_xlabel('4-GP det(J) max/min ratio (clipped @ 2.2)', fontsize=9.5)
ax.grid(True, ls=':', alpha=0.5)
ax.legend(loc='upper right', fontsize=8.0)

fig.suptitle('Skin C3D10 Mesh Quality Histograms (Nemade & Shikalgar, 2020 Criteria)', fontsize=11.5, fontweight='bold', color='#142A4F', y=0.98)
plt.tight_layout(rect=[0, 0, 1, 0.94])
plt.savefig(OUT_PNG, dpi=180)
print('Saved', OUT_PNG)
