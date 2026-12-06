# -*- coding: utf-8 -*-
"""P2: Standardize Bearing Load & Audit True Cavity-Surface Tie Interface (SKIN_INNER).
Builds shared LATTICE-1 (graded Diamond L=10.0, h=0.45 mm, rho=[0.20,0.36]) on frozen skin_v2_compact,
computes exact point-to-triangle distances to SKIN_INNER triangles (separating cavity-boundary lattice
nodes from interior TPMS sheet nodes), exports gap audit JSON + PNG, and writes 4 P2 .inp decks:
  1. p2_oldload_tie060.inp   (equal-nodal *Cload on RING_NODES + SKIN_INNER tie tol 0.60)
  2. p2_distload_tie060.inp  (area-weighted *Distributing on RING_SURF + SKIN_INNER tie tol 0.60)
  3. p2_distload_tie045.inp  (area-weighted *Distributing on RING_SURF + SKIN_INNER tie tol 0.45)
  4. p2_distload_tie080.inp  (area-weighted *Distributing on RING_SURF + SKIN_INNER tie tol 0.80)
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
OUT_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond_verification_20261202\p2_load_tie'
CELL = 10.0
H = 0.45
RHO_HOT, RHO_MID, RHO_BASE, BLEND_MM = 0.36, 0.24, 0.20, 2.0
OFFSET = 10000000
FORCE = np.array([4000.0, 0.0, -4000.0])
K = 2.0 * math.pi / CELL

if not os.path.exists(OUT_DIR):
    os.makedirs(OUT_DIR)


def tpms_diamond(x, y, z):
    sx, cx = np.sin(x), np.cos(x)
    sy, cy = np.sin(y), np.cos(y)
    sz, cz = np.sin(z), np.cos(z)
    return sx * sy * sz + sx * cy * cz + cx * sy * cz + cx * cy * sz


def smooth_box_weight(px, pz, xmin, xmax, zmin, zmax, blend):
    dx = np.maximum(np.maximum(xmin - px, px - xmax), 0.0)
    dz = np.maximum(np.maximum(zmin - pz, pz - zmax), 0.0)
    d_out = np.sqrt(dx * dx + dz * dz)
    dx_in = np.minimum(px - xmin, xmax - px)
    dz_in = np.minimum(pz - zmin, zmax - pz)
    d_in = np.minimum(dx_in, dz_in)
    signed_dist = np.where(d_out > 0.0, d_out, -d_in)
    u = np.clip((0.5 * blend - signed_dist) / max(blend, 1e-6), 0.0, 1.0)
    return 0.5 - 0.5 * np.cos(math.pi * u)


def graded_rho_field(px, pz):
    w_hot = smooth_box_weight(px, pz, 100.0, 121.0, 22.0, 75.0, BLEND_MM)
    w_base = smooth_box_weight(px, pz, -10.0, 60.0, -10.0, 35.0, BLEND_MM)
    rho = RHO_MID + w_hot * (RHO_HOT - RHO_MID) + w_base * (RHO_BASE - RHO_MID)
    return np.clip(rho, min(RHO_BASE, RHO_MID, RHO_HOT), max(RHO_BASE, RHO_MID, RHO_HOT))


def threshold_from_rho(rho_arr):
    rng = np.random.RandomState(0).uniform(0.0, 2.0 * math.pi, (3, 400000))
    f_ref = np.sort(np.abs(tpms_diamond(rng[0], rng[1], rng[2])))
    idx = np.clip((rho_arr * (len(f_ref) - 1)).astype(int), 0, len(f_ref) - 1)
    return f_ref[idx]


def point_to_triangles_min_dist(pts, tri_verts, tri_centroids):
    """Exact minimum Euclidean distance from each point in pts (M,3) to triangles tri_verts (T,3,3)."""
    tree = cKDTree(tri_centroids)
    k_cand = min(16, len(tri_centroids))
    _, cand_idx = tree.query(pts, k=k_cand)  # (M, k)
    if k_cand == 1:
        cand_idx = cand_idx[:, None]

    # Exact vectorized point-to-triangle distance (Eberly / Christer Ericson algorithm)
    best_d2 = np.full(len(pts), np.inf, dtype=np.float64)
    A_all = tri_verts[cand_idx, 0]  # (M, k, 3)
    B_all = tri_verts[cand_idx, 1]
    C_all = tri_verts[cand_idx, 2]
    AB = B_all - A_all
    AC = C_all - A_all
    AP = pts[:, None, :] - A_all

    d1 = (AB * AP).sum(axis=-1)
    d2 = (AC * AP).sum(axis=-1)
    d3 = (AB * (pts[:, None, :] - B_all)).sum(axis=-1)
    d4 = (AC * (pts[:, None, :] - B_all)).sum(axis=-1)
    d5 = (AB * (pts[:, None, :] - C_all)).sum(axis=-1)
    d6 = (AC * (pts[:, None, :] - C_all)).sum(axis=-1)

    vc = d1 * d4 - d3 * d2
    vb = d5 * d2 - d1 * d6
    va = d3 * d6 - d5 * d4

    # Default barycentric face interior
    denom = 1.0 / np.maximum(va + vb + vc, 1e-30)
    v_b = vb * denom
    w_b = vc * denom
    q = A_all + AB * v_b[..., None] + AC * w_b[..., None]

    # Vertex A
    mA = (d1 <= 0.0) & (d2 <= 0.0)
    q = np.where(mA[..., None], A_all, q)
    # Vertex B
    mB = (d3 >= 0.0) & (d4 <= d3)
    q = np.where(mB[..., None], B_all, q)
    # Edge AB
    vAB = d1 / np.where(np.abs(d1 - d3) > 1e-30, d1 - d3, 1.0)
    mAB = (vc <= 0.0) & (d1 >= 0.0) & (d3 <= 0.0) & (~mA) & (~mB)
    q = np.where(mAB[..., None], A_all + vAB[..., None] * AB, q)
    # Vertex C
    mC = (d6 >= 0.0) & (d5 <= d6)
    q = np.where(mC[..., None], C_all, q)
    # Edge AC
    wAC = d2 / np.where(np.abs(d2 - d6) > 1e-30, d2 - d6, 1.0)
    mAC = (vb <= 0.0) & (d2 >= 0.0) & (d6 <= 0.0) & (~mA) & (~mC)
    q = np.where(mAC[..., None], A_all + wAC[..., None] * AC, q)
    # Edge BC
    wBC = (d4 - d3) / np.where(np.abs((d4 - d3) + (d5 - d6)) > 1e-30, (d4 - d3) + (d5 - d6), 1.0)
    mBC = (va <= 0.0) & ((d4 - d3) >= 0.0) & ((d5 - d6) >= 0.0) & (~mB) & (~mC)
    q = np.where(mBC[..., None], B_all + wBC[..., None] * (C_all - B_all), q)

    d2_cand = ((pts[:, None, :] - q) ** 2).sum(axis=-1)
    best_d2 = d2_cand.min(axis=1)
    return np.sqrt(best_d2)


def main():
    skin_stats = json.load(open(os.path.join(SKIN_DIR, 'skin_stats.json')))
    skin_inp = os.path.join(SKIN_DIR, 'skin_mesh.inp')
    ctet = np.load(os.path.join(SKIN_DIR, 'core_tets.npy'))

    # 1. Build voxel grid aligned at y=0 and rasterize core_tets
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

    rho_vox = graded_rho_field(px, pz)
    th_vox = threshold_from_rho(rho_vox)
    f_vox = np.abs(tpms_diamond(K * px, K * py, K * pz))
    raw_keep = f_vox <= th_vox

    solid = np.zeros(n, dtype=bool)
    solid[ii[raw_keep], jj[raw_keep], kk[raw_keep]] = True
    n_raw = int(solid.sum())
    lbl, n_comp = ndimage.label(solid, structure=ndimage.generate_binary_structure(3, 1))
    if n_comp > 1:
        counts = np.bincount(lbl.ravel())[1:]
        solid = (lbl == (int(np.argmax(counts)) + 1))
    n_kept = int(solid.sum())
    print('P2 LATTICE-1 voxels: raw=%d kept=%d dropped=%d (%.3f %%)' % (
        n_raw, n_kept, n_raw - n_kept, 100.0 * (n_raw - n_kept) / n_raw))

    ki, kj, kk2 = np.where(solid)
    n_shape = (int(n[0]) + 1, int(n[1]) + 1, int(n[2]) + 1)
    used = np.zeros(n_shape, dtype=bool)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                used[dx:int(n[0]) + dx, dy:int(n[1]) + dy, dz:int(n[2]) + dz] |= solid
    ui, uj, uk = np.nonzero(used)
    grid_nodes = np.column_stack([ui, uj, uk])
    n_lat_nodes = int(len(grid_nodes))
    node_ids = OFFSET + 1 + np.arange(n_lat_nodes, dtype=np.int64)
    node_map = np.full(n_shape, -1, dtype=np.int64)
    node_map[ui, uj, uk] = node_ids
    n_xyz = np.column_stack([lo[0] + ui * H, lo[1] + uj * H, lo[2] + uk * H])

    c3d8_off = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
    conn = np.column_stack([node_map[ki + dx, kj + dy, kk2 + dz] for dx, dy, dz in c3d8_off])

    # Classify each lattice node by how many of its 8 incident voxels are:
    #   (a) solid, (b) inside cavity `inside`
    # True cavity-boundary lattice node: touches >=1 solid voxel AND >=1 OUTSIDE-cavity cell (!inside)
    # Interior TPMS wall surface node: touches <8 solid voxels, ALL 8 incident cells are inside cavity!
    solid_pad = np.pad(solid.astype(np.int8), 1, mode='constant', constant_values=0)
    inside_pad = np.pad(inside.astype(np.int8), 1, mode='constant', constant_values=0)
    inc_solid = np.zeros(n_lat_nodes, dtype=np.int8)
    inc_inside = np.zeros(n_lat_nodes, dtype=np.int8)
    # Note: corner (ui, uj, uk) touches voxels (ui-dx, uj-dy, uk-dz) -> shifted +1 in padded grid = (ui+1-dx)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                inc_solid += solid_pad[ui + 1 - dx, uj + 1 - dy, uk + 1 - dz]
                inc_inside += inside_pad[ui + 1 - dx, uj + 1 - dy, uk + 1 - dz]

    is_cav_boundary = inc_inside < 8
    is_interior_tpms = (~is_cav_boundary) & (inc_solid < 8)
    print('Lattice node topology: total=%d | cavity-boundary=%d | interior-TPMS-surface=%d | fully-internal=%d' % (
        n_lat_nodes, int(is_cav_boundary.sum()), int(is_interior_tpms.sum()), int((~is_cav_boundary & (inc_solid == 8)).sum())))

    # Parse SKIN_INNER triangles & all skin nodes from skin_mesh.inp
    txt = open(skin_inp, 'r').read()
    m_node = re.search(r'^\*Node\s*\n([^*]+)', txt, re.M | re.I)
    m_elem = re.search(r'^\*Element[^\n]*\n([^*]+)', txt, re.M | re.I)
    m_inner = re.search(r'\*Surface,\s*type=ELEMENT,\s*name=SKIN_INNER\s*\n([^*]+)', txt, re.I)
    sn = np.fromstring(m_node.group(1).replace(',', ' '), sep=' ').reshape(-1, 4)
    se = np.fromstring(m_elem.group(1).replace(',', ' '), sep=' ', dtype=np.int64).reshape(-1, 11)
    max_snid = int(sn[:, 0].max())
    sn_xyz = np.zeros((max_snid + 1, 3), dtype=np.float64)
    sn_xyz[sn[:, 0].astype(np.int64)] = sn[:, 1:]
    el_map = np.zeros((int(se[:, 0].max()) + 1, 10), dtype=np.int64)
    el_map[se[:, 0]] = se[:, 1:]
    FACES = ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0))
    tri_list = []
    for ln in m_inner.group(1).strip().splitlines():
        el_s, f_s = ln.split(',')
        el_id = int(el_s)
        f_idx = int(f_s.strip()[1:]) - 1
        c3 = [el_map[el_id, k] for k in FACES[f_idx]]
        tri_list.append(c3)
    tri_arr = np.array(tri_list, dtype=np.int64)
    tri_verts = sn_xyz[tri_arr]        # (T, 3, 3)
    tri_cen = tri_verts.mean(axis=1)   # (T, 3)

    # Exact point-to-triangle distance to SKIN_INNER ONLY for candidate boundary nodes (dist to tri_cen <= 2.5 mm)
    cen_tree = cKDTree(tri_cen)
    d_cen, _ = cen_tree.query(n_xyz)
    cand_mask = d_cen <= 2.5
    d_tri = np.full(n_lat_nodes, np.inf, dtype=np.float64)
    d_tri[cand_mask] = point_to_triangles_min_dist(n_xyz[cand_mask], tri_verts, tri_cen)

    # Also compute legacy all-skin-node nearest distance for exact comparison
    all_skin_tree = cKDTree(sn[:, 1:])
    d_all_skin_nodes, _ = all_skin_tree.query(n_xyz)

    in_hotB = (n_xyz[:, 0] >= 100.0) & (n_xyz[:, 0] <= 121.0) & (n_xyz[:, 2] >= 22.0) & (n_xyz[:, 2] <= 75.0)
    tie_audit = {
        'skin_inner_triangles': int(len(tri_verts)),
        'lattice_total_nodes': n_lat_nodes,
        'lattice_cavity_boundary_nodes': int(is_cav_boundary.sum()),
        'lattice_cavity_boundary_in_hotB': int((is_cav_boundary & in_hotB).sum()),
        'legacy_all_skin_node_dist_le_0_60': {
            'total_selected': int((d_all_skin_nodes <= 0.60).sum()),
            'cav_boundary_selected': int(((d_all_skin_nodes <= 0.60) & is_cav_boundary).sum()),
            'cav_boundary_missed': int(((d_all_skin_nodes > 0.60) & is_cav_boundary).sum()),
            'interior_tpms_captured': int(((d_all_skin_nodes <= 0.60) & is_interior_tpms).sum()),
            'fully_internal_captured': int(((d_all_skin_nodes <= 0.60) & (~is_cav_boundary) & (~is_interior_tpms)).sum()),
        },
        'exact_SKIN_INNER_tri_dist_sensitivity': {},
        'cav_boundary_gap_percentiles_mm': {
            'min': round(float(d_tri[is_cav_boundary].min()), 5),
            'mean': round(float(d_tri[is_cav_boundary].mean()), 5),
            'p95': round(float(np.percentile(d_tri[is_cav_boundary], 95.0)), 5),
            'p99': round(float(np.percentile(d_tri[is_cav_boundary], 99.0)), 5),
            'max': round(float(d_tri[is_cav_boundary].max()), 5),
            'hotB_max': round(float(d_tri[is_cav_boundary & in_hotB].max()), 5),
        },
    }
    for tol in (0.45, 0.60, 0.80):
        # Important: tie ONLY true cavity-boundary nodes or inspect what happens with/without filtering!
        sel_all = d_tri <= tol
        tie_audit['exact_SKIN_INNER_tri_dist_sensitivity']['%.2f' % tol] = {
            'all_nodes_within_tol': int(sel_all.sum()),
            'cav_boundary_tied': int((sel_all & is_cav_boundary).sum()),
            'cav_boundary_untied': int((~sel_all & is_cav_boundary).sum()),
            'hotB_cav_boundary_untied': int((~sel_all & is_cav_boundary & in_hotB).sum()),
            'interior_tpms_captured_if_unfiltered': int((sel_all & is_interior_tpms).sum()),
        }

    json.dump(tie_audit, open(os.path.join(OUT_DIR, 'p2_tie_gap_audit.json'), 'w'), indent=2)
    print('TIE AUDIT SUMMARY:\n' + json.dumps(tie_audit, indent=2))

    # Render quick matplotlib section (|y|<0.9 mm) showing tied vs untied boundary & captured interior nodes
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 5.2), dpi=220)
    slab = np.abs(n_xyz[:, 1]) <= 0.90
    for idx_p, (tol_v, title) in enumerate([(0.60, 'SKIN_INNER exact tri distance (tol = 0.60 mm)'),
                                            (0.80, 'SKIN_INNER exact tri distance (tol = 0.80 mm)')]):
        m_tied = slab & is_cav_boundary & (d_tri <= tol_v)
        m_untied = slab & is_cav_boundary & (d_tri > tol_v)
        m_cap = slab & (~is_cav_boundary) & (d_tri <= tol_v)
        ax[idx_p].scatter(n_xyz[m_tied, 0], n_xyz[m_tied, 2], s=3, c='#0F766E', label='Tied cav boundary (%d)' % int((is_cav_boundary & (d_tri <= tol_v)).sum()))
        if m_untied.any():
            ax[idx_p].scatter(n_xyz[m_untied, 0], n_xyz[m_untied, 2], s=14, c='#DC2626', label='Untied cav boundary (%d)' % int((is_cav_boundary & (d_tri > tol_v)).sum()))
        if m_cap.any():
            ax[idx_p].scatter(n_xyz[m_cap, 0], n_xyz[m_cap, 2], s=10, c='#D97706', marker='x', label='Interior captured (%d)' % int((~is_cav_boundary & (d_tri <= tol_v)).sum()))
        ax[idx_p].set_aspect('equal')
        ax[idx_p].set_title(title, fontsize=10, fontweight='bold')
        ax[idx_p].set_xlabel('x (mm)')
        ax[idx_p].set_ylabel('z (mm)')
        ax[idx_p].legend(loc='upper left', fontsize=8)
    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'p2_tie_gaps_section.png'), dpi=220)
    plt.close(fig)

    # Write shared LATTICE section + skin include or full .inp variants
    ring_n = int(skin_stats['ring_nodes'])
    f_node = FORCE / float(ring_n)
    skin_body = open(skin_inp, 'r').read()

    # Compute exact quadratic-triangle Gauss-integrated area & centroid of RING_SURF for consistent *Dsload TRVEC
    m_ring = re.search(r'\*Surface,\s*type=ELEMENT,\s*name=RING_SURF\s*\n([^*]+)', txt, re.I)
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
    print('RING_SURF faces=%d, A_quad=%.6f mm2, TRVEC_mag=%.6f MPa' % (len(t6_xyz), ring_area_quad, trvec_mag))

    # For clean P2 solves:
    # - p2_oldload_tie060 preserves legacy equal-nodal *Cload + all-skin-node distance <= 0.60 mm on skin_v2_compact
    # - p2_distload_tie045/060/080 standardize bearing load via *Dsload TRVEC on RING_SURF (because *Distributing
    #   exceeds 13 GB memory limit [21,023 MB vs 11,365 MB]) and filter tie slave strictly to is_cav_boundary
    #   so 25k-49k interior TPMS wall nodes are NOT falsely welded to SKIN_INNER.
    variants = [
        ('p2_oldload_tie060', 'equal_nodal', 0.60, 'legacy_all_nodes'),
        ('p2_distload_tie060', 'dsload_trvec', 0.60, 'cav_boundary_only'),
        ('p2_distload_tie045', 'dsload_trvec', 0.45, 'cav_boundary_only'),
        ('p2_distload_tie080', 'dsload_trvec', 0.80, 'cav_boundary_only'),
    ]

    # Build LATTICE part string once up to *Node + *Element
    lat_head = ['*Part, name=LATTICE', '*Node']
    lat_head += ['%d, %.5f, %.5f, %.5f' % (nid, x, y, z) for nid, (x, y, z) in zip(node_ids, n_xyz)]
    lat_head.append('*Element, type=C3D8, elset=LATTICE')
    lat_head += ['%d, %s' % (OFFSET + 1 + idx_e, ', '.join(str(int(v)) for v in row)) for idx_e, row in enumerate(conn)]
    lat_head_str = '\n'.join(lat_head) + '\n'

    for job_name, load_mode, tol, tie_filter in variants:
        if tie_filter == 'legacy_all_nodes':
            tie_nodes = np.sort(node_ids[d_all_skin_nodes <= tol])
        else:
            tie_nodes = np.sort(node_ids[is_cav_boundary & (d_tri <= tol)])
        inp_path = os.path.join(OUT_DIR, job_name + '.inp')
        with open(inp_path, 'w') as fp:
            fp.write('*Heading\nP2 %s (skin_v2_compact, load=%s, tie_tol=%.2f, filter=%s)\n' % (
                job_name, load_mode, tol, tie_filter))
            fp.write('*Part, name=SKIN\n')
            fp.write(skin_body)
            fp.write('*Solid Section, elset=SKIN, material=TI64\n,\n*End Part\n')
            fp.write(lat_head_str)
            fp.write('*Nset, nset=LAT_TIE\n')
            for k0 in range(0, len(tie_nodes), 16):
                fp.write(', '.join(str(int(v)) for v in tie_nodes[k0:k0 + 16]) + '\n')
            fp.write('*Surface, type=NODE, name=LAT_SLAVE\nLAT_TIE, 1.\n')
            fp.write('*Solid Section, elset=LATTICE, material=TI64\n,\n*End Part\n')
            fp.write('*Assembly, name=Assembly\n')
            fp.write('*Instance, name=SKIN-1, part=SKIN\n*End Instance\n')
            fp.write('*Instance, name=LATTICE-1, part=LATTICE\n*End Instance\n')
            fp.write('*Tie, name=SKIN_LATTICE, adjust=NO, position tolerance=%.3f\n' % tol)
            fp.write('LATTICE-1.LAT_SLAVE, SKIN-1.SKIN_INNER\n')
            fp.write('*End Assembly\n')
            fp.write('*Material, name=TI64\n*Elastic\n113763., 0.35\n*Density\n4.43e-09\n')
            fp.write('*Boundary\nSKIN-1.BOLT_NODES, ENCASTRE\n')
            fp.write('*Step, name=Load, nlgeom=NO, solver=ITERATIVE\n*Static\n')
            if load_mode == 'equal_nodal':
                fp.write('*Cload\nSKIN-1.RING_NODES, 1, %.6e\nSKIN-1.RING_NODES, 3, %.6e\n' % (f_node[0], f_node[2]))
            else:
                fp.write('*Dsload\nSKIN-1.RING_SURF, TRVEC, %.10e, %.12f, %.12f, %.12f\n' % (
                    trvec_mag, trvec_dir[0], trvec_dir[1], trvec_dir[2]))
            fp.write('*Output, field\n*Node Output\nU, RF\n*Element Output\nS, EVOL, ELSE\n')
            fp.write('*Output, history\n*Energy Output\nALLSE, ALLWK\n*End Step\n')
        print('Wrote %s (tie_nodes=%d, mode=%s, filter=%s)' % (inp_path, len(tie_nodes), load_mode, tie_filter))


if __name__ == '__main__':
    main()
