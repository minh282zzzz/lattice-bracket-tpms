# -*- coding: utf-8 -*-
"""Independent C3D10 Jacobian & Quality Auditor (Python 3 + NumPy).
Checks det(J) across 18 canonical sample points per element:
  - 4 Gauss points (interior quadrature points)
  - 4 Corner vertices
  - 6 Mid-edge nodes
  - 4 Face centroids
Reproduces Codex straight-tet (+1) & reflection (-1) self-tests before running.
Also computes straight-edge mean-ratio quality Q and edge-length aspect ratio AR
(kept distinct from Abaqus .dat shape factor).
"""
from __future__ import print_function
import argparse
import json
import math
import os
import re
import numpy as np

DL = np.vstack((-np.ones(3), np.eye(3)))  # dL/dxi (4x3) where L0 = 1 - xi1 - xi2 - xi3
PAIRS = ((0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3))

A_GP = (5.0 - math.sqrt(5.0)) / 20.0
B_GP = (5.0 + 3.0 * math.sqrt(5.0)) / 20.0
SAMPLE_GROUPS = {
    'gp4': [(B_GP, A_GP, A_GP, A_GP), (A_GP, B_GP, A_GP, A_GP), (A_GP, A_GP, B_GP, A_GP), (A_GP, A_GP, A_GP, B_GP)],
    'vertex4': [(1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 1.0, 0.0), (0.0, 0.0, 0.0, 1.0)],
    'midedge6': [
        (0.5, 0.5, 0.0, 0.0), (0.0, 0.5, 0.5, 0.0), (0.5, 0.0, 0.5, 0.0),
        (0.5, 0.0, 0.0, 0.5), (0.0, 0.5, 0.0, 0.5), (0.0, 0.0, 0.5, 0.5),
    ],
    'face4': [
        (1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0, 0.0), (1.0 / 3.0, 1.0 / 3.0, 0.0, 1.0 / 3.0),
        (0.0, 1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0), (1.0 / 3.0, 0.0, 1.0 / 3.0, 1.0 / 3.0),
    ],
}


def dN_at(L):
    d_c = (4.0 * L[:, None] - 1.0) * DL
    d_m = np.array([4.0 * (L[i] * DL[j] + L[j] * DL[i]) for i, j in PAIRS])
    return np.vstack((d_c, d_m))  # (10, 3)


def dets_at(xyz, L):
    # xyz: (E, 10, 3) -> J = xyz^T @ dN -> shape (E, 3, 3)
    d = dN_at(np.asarray(L, dtype=np.float64))
    return np.linalg.det(np.einsum('eai,aj->eji', xyz, d))


def run_self_test():
    a = np.vstack((np.zeros(3), np.eye(3)))
    reg = np.vstack((a, [(a[i] + a[j]) / 2.0 for i, j in PAIRS]))[None, :, :]
    for grp, pts in SAMPLE_GROUPS.items():
        for L in pts:
            assert np.allclose(dets_at(reg, L), 1.0), 'Self-test failed positive %s %s' % (grp, L)
    ref = reg.copy()
    ref[:, :, 0] *= -1.0
    for grp, pts in SAMPLE_GROUPS.items():
        for L in pts:
            assert np.allclose(dets_at(ref, L), -1.0), 'Self-test failed reflection %s %s' % (grp, L)
    # Curved C3D10 quadrature exact volume check on regular unit tet (vol = 1/6)
    gv = np.mean([np.abs(dets_at(reg, L)) / 6.0 for L in SAMPLE_GROUPS['gp4']])
    assert abs(float(gv) - 1.0 / 6.0) < 1e-14
    print('SELF-TEST OK: 18-point straight tet (+1.0), reflected tet (-1.0), 4-GP volume (1/6) verified.')


def parse_skin_inp(inp_path):
    txt = open(inp_path, 'r').read()
    # Supports standalone skin_mesh.inp (*Node, *Element, type=C3D10)
    m_node = re.search(r'^\*Node\s*\n([^*]+)', txt, re.M | re.I)
    m_elem = re.search(r'^\*Element[^\n]*type=C3D10[^\n]*\n([^*]+)', txt, re.M | re.I)
    nodes = np.fromstring(m_node.group(1).replace(',', ' '), sep=' ').reshape(-1, 4)
    elems = np.fromstring(m_elem.group(1).replace(',', ' '), sep=' ', dtype=np.int64).reshape(-1, 11)
    ord_n = np.argsort(nodes[:, 0])
    nodes = nodes[ord_n]
    idx = np.searchsorted(nodes[:, 0], elems[:, 1:])
    assert np.array_equal(nodes[idx, 0], elems[:, 1:]), 'Node lookup mismatch!'
    xyz = nodes[idx, 1:]  # (E, 10, 3)
    return elems[:, 0], xyz


def audit_mesh(inp_path, out_json=None):
    el_labels, xyz = parse_skin_inp(inp_path)
    # Corner tet quality Q and edge-length AR
    v0, v1, v2, v3 = xyz[:, 0], xyz[:, 1], xyz[:, 2], xyz[:, 3]
    lin_vol = np.abs(np.einsum('ij,ij->i', v1 - v0, np.cross(v2 - v0, v3 - v0))) / 6.0
    edges = [np.linalg.norm(xyz[:, j] - xyz[:, i], axis=1) for i, j in PAIRS]
    edge_mat = np.column_stack(edges)
    l2_sum = (edge_mat ** 2).sum(axis=1)
    Q = 12.0 * np.power(3.0 * lin_vol, 2.0 / 3.0) / np.maximum(l2_sum, 1e-30)
    AR = edge_mat.max(axis=1) / np.maximum(edge_mat.min(axis=1), 1e-30)

    # 4-GP quadratic volume & 18-point Jacobian checks
    gp_dets = np.column_stack([dets_at(xyz, L) for L in SAMPLE_GROUPS['gp4']])
    quad_vol = float((np.abs(gp_dets).mean(axis=1) / 6.0).sum())

    group_res = {}
    all_pts_det = []
    for grp, pts in SAMPLE_GROUPS.items():
        dmat = np.column_stack([dets_at(xyz, L) for L in pts])  # (E, k)
        all_pts_det.append(dmat)
        dmin_el = dmat.min(axis=1)
        bad_idx = np.flatnonzero(dmin_el <= 0.0)
        neg_points = int(np.count_nonzero(dmat <= 0.0))
        abs_ratio = np.abs(dmat).max(axis=1) / np.maximum(np.abs(dmat).min(axis=1), 1e-30)
        group_res[grp] = {
            'points_per_elem': len(pts),
            'total_sample_points': int(dmat.size),
            'non_positive_points': neg_points,
            'non_positive_elems': int(len(bad_idx)),
            'min_detJ': float(dmat.min()),
            'bad_elem_labels_and_min_detJ': [[int(el_labels[i]), round(float(dmin_el[i]), 8)] for i in bad_idx[:50]],
            'max_abs_detJ_ratio': round(float(abs_ratio.max()), 4) if grp == 'gp4' else None,
            'pct_gp4_ratio_lt_2_0': round(100.0 * float(np.count_nonzero(abs_ratio < 2.0)) / len(el_labels), 3) if grp == 'gp4' else None,
        }

    all_mat = np.hstack(all_pts_det)
    any_bad = np.flatnonzero(all_mat.min(axis=1) <= 0.0)

    res = {
        'inp_path': inp_path,
        'elements': int(len(el_labels)),
        'linear_corner_volume_mm3': round(float(lin_vol.sum()), 4),
        'curved_4gp_volume_mm3': round(quad_vol, 4),
        'mean_ratio_Q': {
            'min': round(float(Q.min()), 5),
            'p01': round(float(np.percentile(Q, 1.0)), 5),
            'mean': round(float(Q.mean()), 5),
            'median': round(float(np.median(Q)), 5),
            'pct_gt_0_50': round(100.0 * float(np.count_nonzero(Q > 0.50)) / len(Q), 3),
        },
        'edge_aspect_ratio_AR': {
            'mean': round(float(AR.mean()), 5),
            'p99': round(float(np.percentile(AR, 99.0)), 5),
            'max': round(float(AR.max()), 5),
            'pct_lt_3_0': round(100.0 * float(np.count_nonzero(AR < 3.0)) / len(AR), 3),
        },
        'jacobian_18pt': group_res,
        'total_elems_non_positive_any_18pt': int(len(any_bad)),
        'all_non_positive_labels': [int(el_labels[i]) for i in any_bad[:100]],
    }
    if out_json:
        os.makedirs(os.path.dirname(out_json), exist_ok=True)
        json.dump(res, open(out_json, 'w'), indent=2)
    print(json.dumps(res, indent=2))
    return res


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('inp', help='Path to skin_mesh.inp')
    ap.add_argument('--out', default=None, help='Optional JSON output path')
    args = ap.parse_args()
    run_self_test()
    audit_mesh(args.inp, args.out)
