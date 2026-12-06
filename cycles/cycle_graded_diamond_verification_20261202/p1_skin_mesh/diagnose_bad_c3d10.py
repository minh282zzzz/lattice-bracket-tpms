# -*- coding: utf-8 -*-
"""Inspect geometry & mid-edge offsets of SKIN-1.47526 (worst shape factor) and
the 10 negative-vertex-Jacobian C3D10 elements in skin_mesh_clean/skin_mesh.inp.
"""
import json, math, re
import numpy as np
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_c3d10_jacobian as vj

INP = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond\skin_mesh_clean\skin_mesh.inp'
OUT = Path(r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond_verification_20261202\p1_skin_mesh')
el_labels, xyz = vj.parse_skin_inp(INP)

txt = open(INP, 'r').read()
n_raw = np.fromstring(re.search(r'^\*Node\s*\n([^*]+)', txt, re.M | re.I).group(1).replace(',', ' '), sep=' ').reshape(-1, 4)
e_raw = np.fromstring(re.search(r'^\*Element[^\n]*\n([^*]+)', txt, re.M | re.I).group(1).replace(',', ' '), sep=' ', dtype=np.int64).reshape(-1, 11)

# Parse node sets (BOLT_NODES, RING_NODES, SYM_NODES) and SKIN_FREE
bolt_m = re.search(r'\*Nset,\s*nset=BOLT_NODES\s*\n([^*]+)', txt, re.I)
ring_m = re.search(r'\*Nset,\s*nset=RING_NODES\s*\n([^*]+)', txt, re.I)
bolt_set = set(np.fromstring(bolt_m.group(1).replace(',', ' '), sep=' ', dtype=np.int64).tolist())
ring_set = set(np.fromstring(ring_m.group(1).replace(',', ' '), sep=' ', dtype=np.int64).tolist())

targets = [47526, 50008, 59209, 63392, 63869, 87496, 152397, 161598, 165781, 166258, 189885]
lab2i = {int(l): i for i, l in enumerate(el_labels)}

report = []
for lab in targets:
    i = lab2i[lab]
    c = xyz[i]  # (10, 3)
    nids = e_raw[i, 1:]
    cen4 = c[:4].mean(axis=0)
    lin_det = float(np.linalg.det(np.vstack([c[1]-c[0], c[2]-c[0], c[3]-c[0]]).T))
    v_dets = [float(vj.dets_at(c[None, :, :], L)[0]) for L in vj.SAMPLE_GROUPS['vertex4']]
    gp_dets = [float(vj.dets_at(c[None, :, :], L)[0]) for L in vj.SAMPLE_GROUPS['gp4']]
    mid_dets = [float(vj.dets_at(c[None, :, :], L)[0]) for L in vj.SAMPLE_GROUPS['midedge6']]
    # Mid-edge deviations from straight midpoint (normalized by edge length)
    devs = []
    for k_mid, (a, b) in enumerate(vj.PAIRS):
        mid_straight = 0.5 * (c[a] + c[b])
        edge_len = float(np.linalg.norm(c[b] - c[a]))
        dev = float(np.linalg.norm(c[4 + k_mid] - mid_straight))
        on_bc = ('BOLT' if int(nids[4 + k_mid]) in bolt_set else 'RING' if int(nids[4 + k_mid]) in ring_set else 'NONE')
        devs.append({
            'mid_node': int(nids[4 + k_mid]),
            'edge': [a, b],
            'edge_len_mm': round(edge_len, 4),
            'mid_offset_mm': round(dev, 4),
            'offset_frac_edge': round(dev / max(edge_len, 1e-12), 4),
            'bc_set': on_bc,
        })
    edges = [float(np.linalg.norm(c[b] - c[a])) for a, b in vj.PAIRS]
    report.append({
        'elem': lab,
        'centroid_mm': [round(float(x), 4) for x in cen4],
        'linear_detJ': round(lin_det, 6),
        'min_gp4_detJ': round(min(gp_dets), 6),
        'vertex4_detJ': [round(x, 6) for x in v_dets],
        'min_midedge6_detJ': round(min(mid_dets), 6),
        'edge_lengths_mm': [round(x, 4) for x in edges],
        'max_edge_AR': round(max(edges) / min(edges), 3),
        'mid_edge_devs': devs,
    })

json.dump(report, open(OUT / 'baseline_bad_elems_detail.json', 'w'), indent=2)
print(json.dumps(report[:6], indent=2))
