# -*- coding: utf-8 -*-
"""C10 step A: body-fitted (smooth) junction submodels. NO SOLVE.
Geometry = implicit solid F <= 0 with F = smooth-min(g_lattice, d_skin, R_FIL):
  g_lattice ~ signed distance to the graded Diamond sheet (|f| - th) / |grad f|,
  d_skin    = signed distance to the frozen skin (fine raster + EDT, > 0 in the cavity),
  R_FIL     = 0.5 mm fillet where sheet meets skin (LPBF melt-pool scale), fixed for all h,
so the peak has a mesh-independent geometry. Voxels are chosen by F at their centres (reuses
build_submodels_c10.build_submodel), then every free-surface node that is not on a cut face is moved onto
F = 0 (Newton steps, move <= 0.75 h, rolled back where a C3D8 Jacobian turns <= 0.1 of its voxel value).
Run: abaqus python build_smooth_sub_c10.py <global_job> <rho_hot> [out_dir]
"""
from __future__ import print_function
import json
import math
import os
import re
import sys
import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_submodels_c10 as B
ED = B.eval_diamond   # unpatched field

R_FIL = float(os.environ.get('SUB_RFIL', '0.5'))
FINE = 0.05
HALF_W = float(os.environ.get('SUB_HALF_W', '7.0'))


def make_fields(gd, centre, rho_hot):
    """Return F(points) for the box around centre."""
    cx, cy, cz = centre
    lo = np.array([cx, cy, cz]) - HALF_W - 1.0
    n = int(math.ceil((2 * HALF_W + 2.0) / FINE))
    ax = [lo[k] + (np.arange(n) + 0.5) * FINE for k in range(3)]
    in_skin = np.zeros((n, n, n), dtype=bool)
    for p4, _u in gd['skin_tets']:
        a, b = p4.min(0), p4.max(0)
        i0 = np.maximum(0, np.floor((a - lo) / FINE).astype(int))
        i1 = np.minimum(n, np.ceil((b - lo) / FINE).astype(int))
        if (i1 <= i0).any():
            continue
        Tm = np.array([p4[1] - p4[0], p4[2] - p4[0], p4[3] - p4[0]]).T
        if abs(np.linalg.det(Tm)) < 1e-12:
            continue
        gr = np.stack(np.meshgrid(ax[0][i0[0]:i1[0]], ax[1][i0[1]:i1[1]], ax[2][i0[2]:i1[2]], indexing='ij'), -1)
        q = (gr - p4[0]).dot(np.linalg.inv(Tm).T)
        in_skin[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]] |= (q >= -1e-6).all(-1) & (q.sum(-1) <= 1.0 + 1e-6)
    # signed distance, > 0 outside the skin
    d_grid = (ndimage.distance_transform_edt(~in_skin) - ndimage.distance_transform_edt(in_skin)) * FINE
    f_ref = gd['f_ref']

    def d_skin(p):
        idx = (p - lo) / FINE - 0.5
        return ndimage.map_coordinates(d_grid, idx.T, order=1, mode='nearest')

    def g_lat(p):
        K = B.K
        x, y, z = K * p[:, 0], K * p[:, 1], K * p[:, 2]
        f = ED(x, y, z)
        e = 1e-4
        gx = (ED(x + e, y, z) - ED(x - e, y, z)) / (2 * e)
        gy = (ED(x, y + e, z) - ED(x, y - e, z)) / (2 * e)
        gz = (ED(x, y, z + e) - ED(x, y, z - e)) / (2 * e)
        gn = K * np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-9
        rho = B.graded_rho_24_36(p[:, 0], p[:, 2], 0.27, rho_hot)
        th = f_ref[np.clip((rho * (len(f_ref) - 1)).astype(int), 0, len(f_ref) - 1)]
        return (np.abs(f) - th) / gn

    def F(p):
        a, b = g_lat(p), d_skin(p)
        h = np.clip(0.5 + 0.5 * (b - a) / R_FIL, 0.0, 1.0)
        return b + (a - b) * h - R_FIL * h * (1.0 - h)

    return F, d_skin


def hex_jac(xyz8):
    """Corner Jacobian determinants of C3D8 elements, shape (ne, 8)."""
    nb = [(1, 3, 4), (2, 0, 5), (3, 1, 6), (0, 2, 7), (7, 5, 0), (4, 6, 1), (5, 7, 2), (6, 4, 3)]
    out = []
    for c, (a, b, d) in enumerate(nb):
        e1, e2, e3 = xyz8[:, a] - xyz8[:, c], xyz8[:, b] - xyz8[:, c], xyz8[:, d] - xyz8[:, c]
        out.append(np.einsum('ij,ij->i', e1, np.cross(e2, e3)))
    return np.stack(out, 1)


def snap_deck(inp, F, H):
    txt = open(inp).read()
    m_n = re.search(r'\*Node\n(.*?)\n\*Element', txt, re.S)
    nodes = np.array([[float(v) for v in l.split(',')] for l in m_n.group(1).split('\n')])
    m_e = re.search(r'\*Element, type=C3D8, elset=ALLV\n(.*?)\n\*', txt, re.S)
    conn = np.array([[int(v) for v in l.split(',')] for l in m_e.group(1).split('\n')])[:, 1:] - 1
    drv = set(int(l.split(',')[0]) - 1 for l in txt.split('*Boundary\n')[1].split('*Output')[0].strip().split('\n'))
    xyz0 = nodes[:, 1:].copy()
    # free-surface nodes: on a face used by exactly one element
    faces = np.array([[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    fk = np.sort(conn[:, faces].reshape(-1, 4), 1)
    _u, inv, cnt = np.unique(fk, axis=0, return_inverse=True, return_counts=True)
    surf = np.unique(fk[cnt[inv.ravel()] == 1])
    surf = np.array([s for s in surf if s not in drv])
    p = xyz0[surf].copy()
    for _ in range(6):
        f = F(p)
        e = 0.25 * FINE
        g = np.stack([(F(p + e * np.eye(3)[k]) - F(p - e * np.eye(3)[k])) / (2 * e) for k in range(3)], 1)
        p -= (f / np.maximum((g * g).sum(1), 1e-6))[:, None] * g
        d = p - xyz0[surf]
        dn = np.linalg.norm(d, axis=1)
        p = xyz0[surf] + d * np.minimum(1.0, 0.75 * H / np.maximum(dn, 1e-12))[:, None]
    xyz = xyz0.copy()
    xyz[surf] = p
    ref = H ** 3
    for it in range(12):   # roll back moves that distort elements
        bad = (hex_jac(xyz[conn]) <= 0.1 * ref).any(1)
        if not bad.any():
            break
        bn = np.intersect1d(np.unique(conn[bad]), surf)
        xyz[bn] = 0.5 * (xyz[bn] + xyz0[bn]) if it < 11 else xyz0[bn]
    jac = hex_jac(xyz[conn])
    assert (jac > 0).all(), 'inverted elements remain'
    res = np.abs(F(xyz[surf]))
    lines = ['%d, %.5f, %.5f, %.5f' % (i + 1, x, y, z) for i, (x, y, z) in enumerate(xyz)]
    open(inp, 'w').write(txt[:m_n.start(1)] + '\n'.join(lines) + txt[m_n.end(1):])
    np.save(inp[:-4] + '_xyz.npy', xyz)
    return {'surf_nodes': int(len(surf)), 'res_p50_mm': float(np.median(res)), 'res_p99_mm': float(np.percentile(res, 99)),
            'max_move_mm': float(np.linalg.norm(xyz - xyz0, axis=1).max()),
            'min_jac_ratio': float(jac.min() / ref)}


def main():
    job, rho_hot = sys.argv[1], float(sys.argv[2])
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, '..', 'stepA')
    if not os.path.exists(out):
        os.makedirs(out)
    B.OUT_DIR = out
    B.TIER1_DIR = os.path.dirname(os.path.abspath(job)) if os.sep in job else B.TIER1_DIR
    job = os.path.basename(job)
    vf = json.load(open(os.path.join(B.TIER1_DIR, job + '_verify.json')))
    centre = vf['stress_and_sf']['LATTICE-1']['peak'].get('approx_xyz') or B.C10_PEAK
    if os.environ.get('SUB_CENTRE'):
        centre = [float(v) for v in os.environ['SUB_CENTRE'].split(',')]
    gd = B.load_global(job, centre)
    F, _ = make_fields(gd, centre, rho_hot)
    # voxel choice by F: build_submodel keeps |eval_diamond| <= th, so hand it 0 where F <= 0
    orig = B.eval_diamond
    B.eval_diamond = lambda x, y, z: np.where(F(np.column_stack([x, y, z]) / B.K) <= 0.0, 0.0, 1e9)
    B.graded_rho_24_36 = (lambda px, pz, lo=0.27, hi=rho_hot, f=B.graded_rho_24_36: f(px, pz, lo, hi))
    res = []
    hs = [float(v) for v in os.environ.get('SUB_H', '0.30,0.20,0.15').split(',')]
    for h in hs:
        name = 'c10s_h%03d_box%d%s' % (int(round(h * 100)), int(round(HALF_W)), os.environ.get('SUB_TAG', ''))
        r = B.build_submodel(name, HALF_W, 'C3D8', centre, gd, 'c10_graded_L12_b27', h)
        r.update(snap_deck(os.path.join(out, name + '.inp'), F, h))
        r.update({'fillet_mm': R_FIL, 'rho_hot': rho_hot, 'global_job': job})
        print(json.dumps(r))
        assert r['dof'] < 1.6e6, 'submodel too large'
        res.append(r)
    B.eval_diamond = orig
    json.dump(res, open(os.path.join(out, 'smooth_manifest_box%d.json' % int(round(HALF_W))), 'w'), indent=2)


if __name__ == '__main__':
    main()
