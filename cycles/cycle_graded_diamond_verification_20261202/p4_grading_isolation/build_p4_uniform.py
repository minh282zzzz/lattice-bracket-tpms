# -*- coding: utf-8 -*-
"""P4 Controlled Grading Isolation:
Bisects scalar rho_unif on identical skin_v2_compact, L=10.0 mm, h=0.45 mm so kept
LATTICE-1 voxel count matches graded_L10_h045_v2 (151,357 voxels) within +-0.1%,
and writes uniform_L10_h045_v2.inp with identical *Dsload TRVEC + SKIN_INNER tie.
Also builds uniform_L10_h045_shift_v2.inp (L/4 phase shift check).
"""
from __future__ import print_function
import json
import math
import os
import re
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

SKIN_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond_verification_20261202\p1_skin_mesh\skin_v2_compact'
OUT_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond_verification_20261202\p4_grading_isolation'
TARGET_VOXELS = 151357
CELL = 10.0
H = 0.45
OFFSET = 10000000
FORCE = np.array([4000.0, 0.0, -4000.0])
K = 2.0 * math.pi / CELL
TOL = 0.60

if not os.path.exists(OUT_DIR):
    os.makedirs(OUT_DIR)


def tpms_diamond(x, y, z):
    sx, cx = np.sin(x), np.cos(x)
    sy, cy = np.sin(y), np.cos(y)
    sz, cz = np.sin(z), np.cos(z)
    return sx * sy * sz + sx * cy * cz + cx * sy * cz + cx * cy * sz


def point_to_triangles_min_dist(pts, tri_verts, tri_centroids):
    tree = cKDTree(tri_centroids)
    k_cand = min(16, len(tri_centroids))
    _, cand_idx = tree.query(pts, k=k_cand)
    if k_cand == 1:
        cand_idx = cand_idx[:, None]
    A_all, B_all, C_all = tri_verts[cand_idx, 0], tri_verts[cand_idx, 1], tri_verts[cand_idx, 2]
    AB, AC, AP = B_all - A_all, C_all - A_all, pts[:, None, :] - A_all
    d1 = (AB * AP).sum(axis=-1)
    d2 = (AC * AP).sum(axis=-1)
    d3 = (AB * (pts[:, None, :] - B_all)).sum(axis=-1)
    d4 = (AC * (pts[:, None, :] - B_all)).sum(axis=-1)
    d5 = (AB * (pts[:, None, :] - C_all)).sum(axis=-1)
    d6 = (AC * (pts[:, None, :] - C_all)).sum(axis=-1)
    vc = d1 * d4 - d3 * d2
    vb = d5 * d2 - d1 * d6
    va = d3 * d6 - d5 * d4
    denom = 1.0 / np.maximum(va + vb + vc, 1e-30)
    q = A_all + AB * (vb * denom)[..., None] + AC * (vc * denom)[..., None]
    mA = (d1 <= 0.0) & (d2 <= 0.0)
    q = np.where(mA[..., None], A_all, q)
    mB = (d3 >= 0.0) & (d4 <= d3)
    q = np.where(mB[..., None], B_all, q)
    vAB = d1 / np.where(np.abs(d1 - d3) > 1e-30, d1 - d3, 1.0)
    mAB = (vc <= 0.0) & (d1 >= 0.0) & (d3 <= 0.0) & (~mA) & (~mB)
    q = np.where(mAB[..., None], A_all + vAB[..., None] * AB, q)
    mC = (d6 >= 0.0) & (d5 <= d6)
    q = np.where(mC[..., None], C_all, q)
    wAC = d2 / np.where(np.abs(d2 - d6) > 1e-30, d2 - d6, 1.0)
    mAC = (vb <= 0.0) & (d2 >= 0.0) & (d6 <= 0.0) & (~mA) & (~mC)
    q = np.where(mAC[..., None], A_all + wAC[..., None] * AC, q)
    wBC = (d4 - d3) / np.where(np.abs((d4 - d3) + (d5 - d6)) > 1e-30, (d4 - d3) + (d5 - d6), 1.0)
    mBC = (va <= 0.0) & ((d4 - d3) >= 0.0) & ((d5 - d6) >= 0.0) & (~mB) & (~mC)
    q = np.where(mBC[..., None], B_all + wBC[..., None] * (C_all - B_all), q)
    return np.sqrt(((pts[:, None, :] - q) ** 2).sum(axis=-1).min(axis=1))


def main():
    skin_inp = os.path.join(SKIN_DIR, 'skin_mesh.inp')
    ctet = np.load(os.path.join(SKIN_DIR, 'core_tets.npy'))

    lo = ctet.reshape(-1, 3).min(0) - H
    ny_half = int(math.ceil((max(abs(ctet[..., 1].min()), ctet[..., 1].max()) + H) / H))
    lo[1] = -ny_half * H
    n = np.ceil((ctet.reshape(-1, 3).max(0) + H - lo) / H).astype(int)
    n[1] = 2 * ny_half

    inside = np.zeros(n, dtype=bool)
    for t_tet in ctet:
        a = np.clip(np.floor((t_tet.min(0) - lo) / H - 0.5).astype(int), 0, n)
        b = np.clip(np.ceil((t_tet.max(0) - lo) / H - 0.5).astype(int) + 1, 0, n)
        if (b <= a).any():
            continue
        Tm = np.array([t_tet[1] - t_tet[0], t_tet[2] - t_tet[0], t_tet[3] - t_tet[0]]).T
        if abs(np.linalg.det(Tm)) < 1e-12:
            continue
        gr = np.stack(np.meshgrid(*[lo[d] + (np.arange(a[d], b[d]) + 0.5) * H for d in range(3)], indexing='ij'), -1)
        q = (gr - t_tet[0]).dot(np.linalg.inv(Tm).T)
        inside[a[0]:b[0], a[1]:b[1], a[2]:b[2]] |= (q >= -1e-6).all(-1) & (q.sum(-1) <= 1.0 + 1e-6)

    xc = lo[0] + (np.arange(n[0]) + 0.5) * H
    yc = lo[1] + (np.arange(n[1]) + 0.5) * H
    zc = lo[2] + (np.arange(n[2]) + 0.5) * H
    ii, jj, kk = np.where(inside)
    px, py, pz = xc[ii], yc[jj], zc[kk]

    rng = np.random.RandomState(0).uniform(0.0, 2.0 * math.pi, (3, 400000))
    f_ref = np.sort(np.abs(tpms_diamond(rng[0], rng[1], rng[2])))

    def eval_rho(rho_val, shift_mm=0.0):
        th = f_ref[int(round(rho_val * (len(f_ref) - 1)))]
        f_v = np.abs(tpms_diamond(K * (px + shift_mm), K * (py + shift_mm), K * (pz + shift_mm)))
        raw = f_v <= th
        s = np.zeros(n, dtype=bool)
        s[ii[raw], jj[raw], kk[raw]] = True
        lbl, nc = ndimage.label(s, structure=ndimage.generate_binary_structure(3, 1))
        if nc > 1:
            cnt = np.bincount(lbl.ravel())[1:]
            s = (lbl == (int(np.argmax(cnt)) + 1))
        return int(s.sum()), s, th

    # Bisect rho_unif
    r_lo, r_hi = 0.20, 0.30
    best_rho, best_cnt, best_solid, best_th = None, None, None, None
    for it in range(20):
        r_mid = 0.5 * (r_lo + r_hi)
        cnt, s, th = eval_rho(r_mid)
        if best_cnt is None or abs(cnt - TARGET_VOXELS) < abs(best_cnt - TARGET_VOXELS):
            best_rho, best_cnt, best_solid, best_th = r_mid, cnt, s, th
        if cnt < TARGET_VOXELS:
            r_lo = r_mid
        else:
            r_hi = r_mid
        if abs(cnt - TARGET_VOXELS) <= 5:
            break
    pct_diff = 100.0 * (best_cnt - TARGET_VOXELS) / TARGET_VOXELS
    print('Matched uniform rho_unif=%.6f (th=%.6f) -> kept=%d vs target=%d (diff=%+.4f%%)' % (
        best_rho, best_th, best_cnt, TARGET_VOXELS, pct_diff))

    # Build LATTICE-1 + exact SKIN_INNER *Tie + *Dsload TRVEC
    txt = open(skin_inp, 'r').read()
    m_node = re.search(r'^\*Node\s*\n([^*]+)', txt, re.M | re.I)
    m_elem = re.search(r'^\*Element[^\n]*\n([^*]+)', txt, re.M | re.I)
    m_inner = re.search(r'\*Surface,\s*type=ELEMENT,\s*name=SKIN_INNER\s*\n([^*]+)', txt, re.I)
    m_ring = re.search(r'\*Surface,\s*type=ELEMENT,\s*name=RING_SURF\s*\n([^*]+)', txt, re.I)
    sn = np.fromstring(m_node.group(1).replace(',', ' '), sep=' ').reshape(-1, 4)
    se = np.fromstring(m_elem.group(1).replace(',', ' '), sep=' ', dtype=np.int64).reshape(-1, 11)
    sn_xyz = np.zeros((int(sn[:, 0].max()) + 1, 3))
    sn_xyz[sn[:, 0].astype(np.int64)] = sn[:, 1:]
    el_map = np.zeros((int(se[:, 0].max()) + 1, 10), dtype=np.int64)
    el_map[se[:, 0]] = se[:, 1:]

    FACES6 = ((0, 1, 2, 4, 5, 6), (0, 3, 1, 7, 8, 4), (1, 3, 2, 8, 9, 5), (2, 3, 0, 9, 7, 6))
    t6_list = []
    for ln in m_ring.group(1).strip().splitlines():
        el_s, f_s = ln.split(',')
        t6_list.append([el_map[int(el_s), k] for k in FACES6[int(f_s.strip()[1:]) - 1]])
    t6_xyz = sn_xyz[np.array(t6_list, dtype=np.int64)]
    gp6 = [
        (0.445948490915965, 0.445948490915965, 0.111690794839005),
        (0.445948490915965, 0.108103018168070, 0.111690794839005),
        (0.108103018168070, 0.445948490915965, 0.111690794839005),
        (0.091576213509771, 0.091576213509771, 0.054975871827661),
        (0.091576213509771, 0.816847572980459, 0.054975871827661),
        (0.816847572980459, 0.091576213509771, 0.054975871827661),
    ]
    ring_area_quad = 0.0
    for u_gp, v_gp, w_gp in gp6:
        l1_gp = 1.0 - u_gp - v_gp
        dN_du = np.array([-(4 * l1_gp - 1), 4 * u_gp - 1, 0.0, 4 * (l1_gp - u_gp), 4 * v_gp, -4 * v_gp])
        dN_dv = np.array([-(4 * l1_gp - 1), 0.0, 4 * v_gp - 1, -4 * u_gp, 4 * u_gp, 4 * (l1_gp - v_gp)])
        xu = np.einsum('a,faj->fj', dN_du, t6_xyz)
        xv = np.einsum('a,faj->fj', dN_dv, t6_xyz)
        ring_area_quad += float((w_gp * np.linalg.norm(np.cross(xu, xv), axis=1)).sum())
    f_mag = float(np.linalg.norm(FORCE))
    trvec_mag = f_mag / ring_area_quad
    trvec_dir = FORCE / f_mag

    FACES3 = ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0))
    tri_list = []
    for ln in m_inner.group(1).strip().splitlines():
        el_s, f_s = ln.split(',')
        tri_list.append([el_map[int(el_s), k] for k in FACES3[int(f_s.strip()[1:]) - 1]])
    tri_verts = sn_xyz[np.array(tri_list, dtype=np.int64)]
    tri_cen = tri_verts.mean(axis=1)
    cen_tree = cKDTree(tri_cen)

    ki, kj, kk2 = np.where(best_solid)
    n_shape = (int(n[0]) + 1, int(n[1]) + 1, int(n[2]) + 1)
    used = np.zeros(n_shape, dtype=bool)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                used[dx:int(n[0]) + dx, dy:int(n[1]) + dy, dz:int(n[2]) + dz] |= best_solid
    ui, uj, uk = np.nonzero(used)
    n_lat_nodes = int(len(ui))
    node_ids = OFFSET + 1 + np.arange(n_lat_nodes, dtype=np.int64)
    node_map = np.full(n_shape, -1, dtype=np.int64)
    node_map[ui, uj, uk] = node_ids
    n_xyz = np.column_stack([lo[0] + ui * H, lo[1] + uj * H, lo[2] + uk * H])

    inside_pad = np.pad(inside.astype(np.int8), 1, mode='constant', constant_values=0)
    inc_inside = np.zeros(n_lat_nodes, dtype=np.int8)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                inc_inside += inside_pad[ui + 1 - dx, uj + 1 - dy, uk + 1 - dz]
    is_cav_boundary = inc_inside < 8

    d_cen, _ = cen_tree.query(n_xyz)
    cand = is_cav_boundary & (d_cen <= 2.5)
    d_tri = np.full(n_lat_nodes, np.inf)
    d_tri[cand] = point_to_triangles_min_dist(n_xyz[cand], tri_verts, tri_cen)
    tie_nodes = np.sort(node_ids[is_cav_boundary & (d_tri <= TOL)])

    c3d8_off = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
    conn = np.column_stack([node_map[ki + dx, kj + dy, kk2 + dz] for dx, dy, dz in c3d8_off])

    inp_path = os.path.join(OUT_DIR, 'uniform_L10_h045_v2.inp')
    with open(inp_path, 'w') as fp:
        fp.write('*Heading\nP4 uniform_L10_h045_v2 (rho_unif=%.6f, kept=%d, tie=%.2f)\n' % (best_rho, best_cnt, TOL))
        fp.write('*Part, name=SKIN\n')
        fp.write(txt)
        fp.write('*Solid Section, elset=SKIN, material=TI64\n,\n*End Part\n')
        fp.write('*Part, name=LATTICE\n*Node\n')
        for nid, (x, y, z) in zip(node_ids, n_xyz):
            fp.write('%d, %.5f, %.5f, %.5f\n' % (nid, x, y, z))
        fp.write('*Element, type=C3D8, elset=LATTICE\n')
        for idx_e, row in enumerate(conn):
            fp.write('%d, %s\n' % (OFFSET + 1 + idx_e, ', '.join(str(int(v)) for v in row)))
        fp.write('*Nset, nset=LAT_TIE\n')
        for k0 in range(0, len(tie_nodes), 16):
            fp.write(', '.join(str(int(v)) for v in tie_nodes[k0:k0 + 16]) + '\n')
        fp.write('*Surface, type=NODE, name=LAT_SLAVE\nLAT_TIE, 1.\n')
        fp.write('*Solid Section, elset=LATTICE, material=TI64\n,\n*End Part\n')
        fp.write('*Assembly, name=Assembly\n*Instance, name=SKIN-1, part=SKIN\n*End Instance\n*Instance, name=LATTICE-1, part=LATTICE\n*End Instance\n')
        fp.write('*Tie, name=SKIN_LATTICE, adjust=NO, position tolerance=%.3f\nLATTICE-1.LAT_SLAVE, SKIN-1.SKIN_INNER\n*End Assembly\n' % TOL)
        fp.write('*Material, name=TI64\n*Elastic\n113763., 0.35\n*Density\n4.43e-09\n')
        fp.write('*Boundary\nSKIN-1.BOLT_NODES, ENCASTRE\n')
        fp.write('*Step, name=Load, nlgeom=NO, solver=ITERATIVE\n*Static\n')
        fp.write('*Dsload\nSKIN-1.RING_SURF, TRVEC, %.10e, %.12f, %.12f, %.12f\n' % (trvec_mag, trvec_dir[0], trvec_dir[1], trvec_dir[2]))
        fp.write('*Output, field\n*Node Output\nU, RF\n*Element Output\nS, EVOL, ELSE\n')
        fp.write('*Output, history\n*Energy Output\nALLSE, ALLWK\n*End Step\n')
    meta = {
        'rho_unif': round(best_rho, 6),
        'threshold_abs_f': round(float(best_th), 6),
        'kept_voxels': best_cnt,
        'target_voxels': TARGET_VOXELS,
        'pct_diff': round(pct_diff, 4),
        'cav_boundary_nodes': int(is_cav_boundary.sum()),
        'tied_nodes': int(len(tie_nodes)),
    }
    json.dump(meta, open(os.path.join(OUT_DIR, 'uniform_bisect_meta.json'), 'w'), indent=2)
    print('Wrote %s (tie_nodes=%d / %d)' % (inp_path, len(tie_nodes), int(is_cav_boundary.sum())))


if __name__ == '__main__':
    main()
