# -*- coding: utf-8 -*-
"""C10: graded Diamond L 12, base 0.27 (p5 wall >= 0.635 mm, unitcell_sweep.json). Copied from C9 build_global_c9.py; write global decks with the build guards restored. NO SOLVE.
Derived from build_tier1_matrix.py.
Run: abaqus python build_global_c9.py <case> [<case> ...] [--out folder]
"""
from __future__ import print_function
import json
import math
import os
import re
import sys
import time
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

SKIN_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_final_20261202\03_Skin_Mesh'
OUT_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_final_20261202\04_Simulations_Tier1'
H = 0.45
OFFSET = 10000000
FORCE = np.array([4000.0, 0.0, -4000.0], dtype=np.float64)
CAV_REF = 56185.54          # cavity volume from the skin build, mm3
MAX_DOF = 3.0e6             # Split-P r50 (3.10 M DOF) ran out of 13 GB
MIN_COMP_VOXELS = 20
MIN_ANCHOR_NODES = 3

K_WALL = {'diamond': 0.267, 'gyroid': 0.327, 'iwp': 0.277, 'schwarzp': 0.437, 'splitp': 0.192}   # w = k*rho*L
GRADED_EXC = 'copy of the existing graded design: 1.42 voxels at the base, kept to isolate the tie tolerance'
# name: type, L, rho (None = graded 24-36 %), tie tolerance, threshold rule, wall exception
CASES = {
    'c10_graded_L12_b27':   ('diamond', 12.0, (0.27, 0.36), 0.60, 'unit', 'formula wall 1.92 voxels at h 0.45 (C9 graded ran at 1.42); same voxel global model as C9'),   # rho_hot kept at C9 value 0.36
    'c10b_hot27': ('diamond', 12.0, (0.27, 0.27), 0.60, 'unit', 'step B rho_hot sweep, same as c10_graded_L12_b27'),
    'c10b_hot32': ('diamond', 12.0, (0.27, 0.32), 0.60, 'unit', 'step B rho_hot sweep, same as c10_graded_L12_b27'),
    'c10b_hot40': ('diamond', 12.0, (0.27, 0.40), 0.60, 'unit', 'step B rho_hot sweep, same as c10_graded_L12_b27'),
    'check_graded_control': ('diamond', 10.0, None, 0.60, 'unit', GRADED_EXC),
    'c9_graded_tie045':     ('diamond', 10.0, None, 0.45, 'unit', GRADED_EXC),
    'c9_graded_tie080':     ('diamond', 10.0, None, 0.80, 'unit', GRADED_EXC),
    'c9_diamond_L12_r36':   ('diamond', 12.0, 0.36, 0.60, 'cavity', None),
    'c9_gyroid_L10_r36':    ('gyroid', 10.0, 0.36, 0.60, 'cavity', None),
    'c9_schwarzp_L10_r27':  ('schwarzp', 10.0, 0.27, 0.60, 'cavity', None),
    'check_splitp_r20':     ('splitp', 10.0, 0.20, 0.60, 'unit', 'guard test'),
}

def eval_tpms(tname, x, y, z):
    sx, cx = np.sin(x), np.cos(x)
    sy, cy = np.sin(y), np.cos(y)
    sz, cz = np.sin(z), np.cos(z)
    if tname == 'diamond':
        return sx * sy * sz + sx * cy * cz + cx * sy * cz + cx * cy * sz
    if tname == 'gyroid':
        return sx * cy + sy * cz + sz * cx
    if tname == 'schwarzp':
        return cx + cy + cz
    if tname == 'iwp':
        return 2.0 * (cx * cy + cy * cz + cz * cx) - (np.cos(2.0 * x) + np.cos(2.0 * y) + np.cos(2.0 * z))
    if tname == 'splitp':
        return (
            1.1 * (np.sin(2.0 * x) * sz * cy + np.sin(2.0 * y) * sx * cz + np.sin(2.0 * z) * sy * cx)
            - 0.2 * (np.cos(2.0 * x) * np.cos(2.0 * y) + np.cos(2.0 * y) * np.cos(2.0 * z) + np.cos(2.0 * z) * np.cos(2.0 * x))
            - 0.4 * (np.cos(2.0 * x) + np.cos(2.0 * y) + np.cos(2.0 * z))
        )
    raise ValueError(tname)


def smooth_box_weight(px, pz, xmin, xmax, zmin, zmax, blend=2.0):
    dx = np.maximum(np.maximum(xmin - px, px - xmax), 0.0)
    dz = np.maximum(np.maximum(zmin - pz, pz - zmax), 0.0)
    d_out = np.sqrt(dx * dx + dz * dz)
    dx_in = np.minimum(px - xmin, xmax - px)
    dz_in = np.minimum(pz - zmin, zmax - pz)
    d_in = np.minimum(dx_in, dz_in)
    signed_dist = np.where(d_out > 0.0, d_out, -d_in)
    u = np.clip((0.5 * blend - signed_dist) / max(blend, 1e-6), 0.0, 1.0)
    return 0.5 - 0.5 * np.cos(math.pi * u)


def graded_rho_24_36(px, pz, lo=0.24, hi=0.36):
    w_hot = smooth_box_weight(px, pz, 100.0, 121.0, 22.0, 75.0, 2.0)
    return np.clip(lo + w_hot * (hi - lo), lo, hi)


def point_to_triangles_min_dist(pts, tri_verts, tri_centroids, cen_tree):
    d_cen, _ = cen_tree.query(pts)
    cand_mask = d_cen <= 2.5
    d_out = np.full(len(pts), np.inf, dtype=np.float64)
    if not cand_mask.any():
        return d_out
    sub_pts = pts[cand_mask]
    k_cand = min(16, len(tri_centroids))
    _, cand_idx = cen_tree.query(sub_pts, k=k_cand)
    if k_cand == 1:
        cand_idx = cand_idx[:, None]
    A_all, B_all, C_all = tri_verts[cand_idx, 0], tri_verts[cand_idx, 1], tri_verts[cand_idx, 2]
    AB, AC, AP = B_all - A_all, C_all - A_all, sub_pts[:, None, :] - A_all
    d1 = (AB * AP).sum(axis=-1)
    d2 = (AC * AP).sum(axis=-1)
    d3 = (AB * (sub_pts[:, None, :] - B_all)).sum(axis=-1)
    d4 = (AC * (sub_pts[:, None, :] - B_all)).sum(axis=-1)
    d5 = (AB * (sub_pts[:, None, :] - C_all)).sum(axis=-1)
    d6 = (AC * (sub_pts[:, None, :] - C_all)).sum(axis=-1)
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
    d_out[cand_mask] = np.sqrt(((sub_pts[:, None, :] - q) ** 2).sum(axis=-1).min(axis=1))
    return d_out


def skin_anchored_filter(solid_raw, is_corner_cav_boundary):
    """Method 1 Ring-Cavity Fix:
    Keep every 6-connected component with >= MIN_COMP_VOXELS voxels that touches >= MIN_ANCHOR_NODES
    cavity-boundary corner nodes (inc_inside < 8), preventing disconnected ring/arm branches from being deleted.
    """
    lbl, n_comp = ndimage.label(solid_raw, structure=ndimage.generate_binary_structure(3, 1))
    if n_comp == 0:
        return solid_raw.copy(), solid_raw.copy(), {'n_comp': 0, 'kept_comps': 0}
    counts = np.bincount(lbl.ravel())  # index 0 = background
    # Map which component IDs touch which cavity-boundary corners:
    # A corner (ci, cj, ck) touches voxel (ci-dx, cj-dy, ck-dz).
    # Instead, mark corners touched by each component via shifted views of lbl:
    b_i, b_j, b_k = np.nonzero(is_corner_cav_boundary)
    nx, ny, nz = solid_raw.shape
    lbl_pad = np.pad(lbl, 1, mode='constant', constant_values=0)
    # (M_b, 8) component IDs incident to each cavity-boundary corner
    inc_cids = np.column_stack([
        lbl_pad[b_i + 1 - dx, b_j + 1 - dy, b_k + 1 - dz]
        for dx in (0, 1) for dy in (0, 1) for dz in (0, 1)
    ])
    # Count unique cavity-boundary nodes touching each component cid
    anchor_counts = np.zeros(n_comp + 1, dtype=np.int64)
    for row_idx in range(8):
        cids_r = inc_cids[:, row_idx]
        # Only count once per node cleanly below if exact, or approximate fast:
    # Exact unique node count per cid: build pairs (cid, node_idx), sort/unique
    n_idx = np.repeat(np.arange(len(b_i), dtype=np.int64), 8)
    c_flat = inc_cids.ravel()
    nz_mask = c_flat > 0
    pairs = c_flat[nz_mask] * np.int64(len(b_i)) + n_idx[nz_mask]
    uniq_pairs = np.unique(pairs)
    uniq_cids = uniq_pairs // np.int64(len(b_i))
    np.add.at(anchor_counts, uniq_cids, 1)

    keep_cids = np.where((counts >= MIN_COMP_VOXELS) & (anchor_counts >= MIN_ANCHOR_NODES))[0]
    keep_cids = keep_cids[keep_cids > 0]
    keep_mask_1d = np.zeros(n_comp + 1, dtype=bool)
    keep_mask_1d[keep_cids] = True
    solid_anchored = keep_mask_1d[lbl]

    largest_cid = int(np.argmax(counts[1:])) + 1
    solid_legacy = (lbl == largest_cid)
    return solid_anchored, solid_legacy, {
        'n_comp': int(n_comp),
        'kept_comps': int(len(keep_cids)),
        'legacy_largest_vox': int(counts[largest_cid]),
        'anchored_vox': int(solid_anchored.sum()),
        'dropped_vox': int(solid_raw.sum() - solid_anchored.sum()),
    }


def main():
    global OUT_DIR
    args = sys.argv[1:]
    if '--out' in args:
        i = args.index('--out'); OUT_DIR = args[i + 1]; del args[i:i + 2]
    assert args and all(a in CASES for a in args), 'cases: ' + ', '.join(sorted(CASES))
    if not os.path.exists(OUT_DIR):
        os.makedirs(OUT_DIR)
    t0 = time.time()
    skin_inp = os.path.join(SKIN_DIR, 'skin_mesh.inp')
    ctet = np.load(os.path.join(SKIN_DIR, 'core_tets.npy'))
    skin_body = open(skin_inp, 'r').read()

    # Parse SKIN_INNER triangles & RING_SURF area once
    m_node = re.search(r'^\*Node\s*\n([^*]+)', skin_body, re.M | re.I)
    m_elem = re.search(r'^\*Element[^\n]*\n([^*]+)', skin_body, re.M | re.I)
    m_inner = re.search(r'\*Surface,\s*type=ELEMENT,\s*name=SKIN_INNER\s*\n([^*]+)', skin_body, re.I)
    m_ring = re.search(r'\*Surface,\s*type=ELEMENT,\s*name=RING_SURF\s*\n([^*]+)', skin_body, re.I)
    sn = np.fromstring(m_node.group(1).replace(',', ' '), sep=' ').reshape(-1, 4)
    se = np.fromstring(m_elem.group(1).replace(',', ' '), sep=' ', dtype=np.int64).reshape(-1, 11)
    sn_xyz = np.zeros((int(sn[:, 0].max()) + 1, 3), dtype=np.float64)
    sn_xyz[sn[:, 0].astype(np.int64)] = sn[:, 1:]
    el_map = np.zeros((int(se[:, 0].max()) + 1, 10), dtype=np.int64)
    el_map[se[:, 0]] = se[:, 1:]

    FACES6 = ((0, 1, 2, 4, 5, 6), (0, 3, 1, 7, 8, 4), (1, 3, 2, 8, 9, 5), (2, 3, 0, 9, 7, 6))
    t6_xyz = sn_xyz[np.array([[el_map[int(ln.split(',')[0]), k] for k in FACES6[int(ln.split(',')[1].strip()[1:]) - 1]]
                              for ln in m_ring.group(1).strip().splitlines()], dtype=np.int64)]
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
    print('RING_SURF A_quad=%.6f mm2, TRVEC_mag=%.6f MPa' % (ring_area_quad, trvec_mag))

    FACES3 = ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0))
    tri_verts = sn_xyz[np.array([[el_map[int(ln.split(',')[0]), k] for k in FACES3[int(ln.split(',')[1].strip()[1:]) - 1]]
                                 for ln in m_inner.group(1).strip().splitlines()], dtype=np.int64)]
    tri_cen = tri_verts.mean(axis=1)
    cen_tree = cKDTree(tri_cen)

    # Rasterize core_tets once at h = 0.45 mm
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
    n_inside = int(len(px))

    # Ring collar zone inside cavity
    in_ring = (np.hypot(px - 111.0, pz - 14.0) <= 13.5) & (pz < 24.5)
    ring_ijk = (ii[in_ring], jj[in_ring], kk[in_ring])

    # Precompute corner cavity-boundary map on (nx+1, ny+1, nz+1) grid
    n_shape = (int(n[0]) + 1, int(n[1]) + 1, int(n[2]) + 1)
    inside_pad = np.pad(inside.astype(np.int8), 1, mode='constant', constant_values=0)
    corner_inc_inside = np.zeros(n_shape, dtype=np.int8)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                corner_inc_inside += inside_pad[1 - dx:int(n[0]) + 2 - dx, 1 - dy:int(n[1]) + 2 - dy, 1 - dz:int(n[2]) + 2 - dz]
    is_corner_cav_boundary = corner_inc_inside < 8

    rng = np.random.RandomState(0).uniform(0.0, 2.0 * math.pi, (3, 400000))

    skin_block = (
        '*Part, name=SKIN\n'
        + skin_body
        + '*Solid Section, elset=SKIN, material=TI64\n,\n*End Part\n'
    )
    def tail_block(TIE_TOL):
        return (
        '*Assembly, name=Assembly\n'
        '*Instance, name=SKIN-1, part=SKIN\n*End Instance\n'
        '*Instance, name=LATTICE-1, part=LATTICE\n*End Instance\n'
        '*Tie, name=SKIN_LATTICE, adjust=NO, position tolerance=%.3f\n'
        'LATTICE-1.LAT_SLAVE, SKIN-1.SKIN_INNER\n'
        '*End Assembly\n'
        '*Material, name=TI64\n*Elastic\n113763., 0.35\n*Density\n4.43e-09\n'
        '*Boundary\nSKIN-1.BOLT_NODES, ENCASTRE\n'
        '*Step, name=Load, nlgeom=NO, solver=ITERATIVE\n*Static\n'
        '*Dsload\nSKIN-1.RING_SURF, TRVEC, %.10e, %.12f, %.12f, %.12f\n'
        '*Output, field\n*Node Output\nU, RF\n*Element Output\nS, EVOL, ELSE\n'
        '*Output, history\n*Energy Output\nALLSE, ALLWK\n*End Step\n'
        ) % (TIE_TOL, trvec_mag, trvec_dir[0], trvec_dir[1], trvec_dir[2])

    c3d8_off = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
    manifest = {
        'h_mm': H,
        'ring_surf_area_mm2': round(ring_area_quad, 6),
        'trvec_mag_MPa': round(trvec_mag, 6),
        'cavity_voxels': n_inside,
        'ring_cavity_voxels': int(in_ring.sum()),
        'jobs': [],
    }

    skin_nodes = len(sn)

    def emit_job(job_name, tname, rho_desc, solid_anchored, solid_legacy, filt_stats, raw_mask, CELL, TIE_TOL, guards):
        ki, kj, kk2 = np.where(solid_anchored)
        used = np.zeros(n_shape, dtype=bool)
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    used[dx:int(n[0]) + dx, dy:int(n[1]) + dy, dz:int(n[2]) + dz] |= solid_anchored
        ui, uj, uk = np.nonzero(used)
        n_lat_nodes = int(len(ui))
        node_ids = OFFSET + 1 + np.arange(n_lat_nodes, dtype=np.int64)
        node_map = np.full(n_shape, -1, dtype=np.int64)
        node_map[ui, uj, uk] = node_ids
        n_xyz = np.column_stack([lo[0] + ui * H, lo[1] + uj * H, lo[2] + uk * H])

        bnd_mask = is_corner_cav_boundary[ui, uj, uk]
        d_tri = np.full(n_lat_nodes, np.inf, dtype=np.float64)
        d_tri[bnd_mask] = point_to_triangles_min_dist(n_xyz[bnd_mask], tri_verts, tri_cen, cen_tree)
        tie_nodes = np.sort(node_ids[bnd_mask & (d_tri <= TIE_TOL)])
        untied_bnd = int((bnd_mask & (d_tri > TIE_TOL)).sum())

        conn = np.column_stack([node_map[ki + dx, kj + dy, kk2 + dz] for dx, dy, dz in c3d8_off])

        raw_ring = int(raw_mask[in_ring].sum())
        leg_ring = int(solid_legacy[ring_ijk].sum())
        anc_ring = int(solid_anchored[ring_ijk].sum())
        ring_pct_before = round(100.0 * leg_ring / max(raw_ring, 1), 2)
        ring_pct_after = round(100.0 * anc_ring / max(raw_ring, 1), 2)

        dof = 3 * (skin_nodes + n_lat_nodes)
        guards['removed_frac'] = round(1.0 - float(solid_anchored.sum()) / raw_mask.sum(), 4)
        guards['rho_error'] = round(abs(float(solid_anchored.sum()) / n_inside - guards['rho_target']) / guards['rho_target'], 4)
        guards['dof'] = int(dof)
        guards['raw_voxels'], guards['kept_voxels'] = int(raw_mask.sum()), int(solid_anchored.sum())
        guards.update((k, filt_stats[k]) for k in ('n_comp', 'kept_comps', 'legacy_largest_vox'))
        bad = []
        if guards['voxels_per_wall'] < 2.0 and not guards['wall_exception']:
            bad.append('wall < 2 voxels')
        if abs(n_inside * H ** 3 - CAV_REF) / CAV_REF >= 0.03:
            bad.append('cavity volume off by > 3 %')
        if guards['rho_error'] >= 0.02:
            bad.append('density off target by > 2 %')
        if guards['removed_frac'] >= 0.02:
            bad.append('removed voxels > 2 %')
        if dof > MAX_DOF:
            bad.append('DOF above limit')
        guards['failed'] = bad
        print(job_name, json.dumps(guards, sort_keys=True))
        if bad:
            print('REJECTED %s: %s (no deck written)' % (job_name, '; '.join(bad)))
            return

        inp_path = os.path.join(OUT_DIR, job_name + '.inp')
        node_lines = ['%d, %.5f, %.5f, %.5f' % (nid, x, y, z) for nid, (x, y, z) in zip(node_ids, n_xyz)]
        elem_lines = ['%d, %d, %d, %d, %d, %d, %d, %d, %d' % (
            OFFSET + 1 + idx_e, r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7])
            for idx_e, r in enumerate(conn)]
        tie_lines = [', '.join(str(int(v)) for v in tie_nodes[k0:k0 + 16]) for k0 in range(0, len(tie_nodes), 16)]

        with open(inp_path, 'w') as fp:
            fp.write('*Heading\nFinal Cycle %s (%s, %s, h=%.2f, L=%.1f, skin-anchored ring fix)\n' % (
                job_name, tname, rho_desc, H, CELL))
            fp.write(skin_block)
            fp.write('*Part, name=LATTICE\n*Node\n')
            fp.write('\n'.join(node_lines) + '\n')
            fp.write('*Element, type=C3D8, elset=LATTICE\n')
            fp.write('\n'.join(elem_lines) + '\n')
            fp.write('*Nset, nset=LAT_TIE\n')
            fp.write('\n'.join(tie_lines) + '\n')
            fp.write('*Surface, type=NODE, name=LAT_SLAVE\nLAT_TIE, 1.\n')
            fp.write('*Solid Section, elset=LATTICE, material=TI64\n,\n*End Part\n')
            fp.write(tail_block(TIE_TOL))

        rec = {
            'job': job_name,
            'type': tname,
            'rho_spec': rho_desc,
            'L_mm': CELL,
            'tie_tol_mm': TIE_TOL,
            'guards': guards,
            'raw_voxels': int(raw_mask.sum()),
            'kept_voxels': int(solid_anchored.sum()),
            'rho_achieved_cavity': round(float(solid_anchored.sum()) / n_inside, 4),
            'lat_nodes': n_lat_nodes,
            'cav_boundary_nodes': int(bnd_mask.sum()),
            'tied_nodes': int(len(tie_nodes)),
            'untied_cav_boundary': untied_bnd,
            'ring_raw_voxels': raw_ring,
            'ring_legacy_pct': ring_pct_before,
            'ring_anchored_pct': ring_pct_after,
            'filter_stats': filt_stats,
        }
        manifest['jobs'].append(rec)
        print('%-28s | vox=%6d (rho=%.4f) | ring %.1f%% -> %.1f%% | comps %d/%d | tie=%d (miss=%d)' % (
            job_name, rec['kept_voxels'], rec['rho_achieved_cavity'],
            ring_pct_before, ring_pct_after, filt_stats['kept_comps'], filt_stats['n_comp'],
            len(tie_nodes), untied_bnd))

    for name in args:
        tname, cell, rho, tie, rule, exc = CASES[name]
        k = 2.0 * math.pi / cell
        fv = np.abs(eval_tpms(tname, k * px, k * py, k * pz))
        f_ref = np.sort(np.abs(eval_tpms(tname, rng[0], rng[1], rng[2])))
        if rho is None or isinstance(rho, tuple):
            r_lo, r_hi = rho or (0.24, 0.36)
            r = graded_rho_24_36(px, pz, r_lo, r_hi)
            th = f_ref[np.clip((r * (len(f_ref) - 1)).astype(int), 0, len(f_ref) - 1)]
            target, rho_min, desc = float(r.mean()), r_lo, 'graded_%.2f_to_%.2f' % (r_lo, r_hi)
        else:
            if rule == 'cavity':   # calibrate the threshold on the real cavity voxels
                th = np.sort(fv)[int(round(rho * (len(fv) - 1)))]
            else:
                th = f_ref[int(round(rho * (len(f_ref) - 1)))]
            target, rho_min, desc = rho, rho, 'uniform_%.2f_%s' % (rho, rule)
        raw = fv <= th
        s_raw = np.zeros(n, dtype=bool)
        s_raw[ii[raw], jj[raw], kk[raw]] = True
        s_anc, s_leg, fst = skin_anchored_filter(s_raw, is_corner_cav_boundary)
        w = K_WALL[tname] * rho_min * cell
        guards = {'wall_mm': round(w, 3), 'voxels_per_wall': round(w / H, 2), 'wall_exception': exc, 'rho_target': round(target, 4)}
        emit_job(name, tname, desc, s_anc, s_leg, fst, raw, cell, tie, guards)

    json.dump(manifest, open(os.path.join(OUT_DIR, 'manifest_%s.json' % args[0]), 'w'), indent=2)
    print('Done in %.1f s -> %s' % (time.time() - t0, OUT_DIR))


if __name__ == '__main__':
    main()
