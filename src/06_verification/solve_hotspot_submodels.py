# -*- coding: utf-8 -*-
"""Final Cycle Phase 2 Track A & B:
Builds & solves 3 fine-mesh (h = 0.20 mm) hot-zone voxel submodels driven by
final_diamond_graded_24_36.odb:
  1. sub_h020_box7_c3d8   (half-width +-7.0 mm, C3D8)
  2. sub_h020_box10_c3d8  (half-width +-10.0 mm, C3D8 -- cut-boundary sensitivity check)
  3. sub_h020_box7_c3d8i  (half-width +-7.0 mm, C3D8I -- incompatible-modes shear-locking check)
Run via: abaqus python solve_hotspot_submodels.py
"""
from __future__ import print_function
import json
import math
import os
import subprocess
import sys
import numpy as np
from odbAccess import openOdb
from scipy import ndimage

PROJECT_ROOT = os.environ.get(
    'LATTICE_PROJECT_ROOT',
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
)
TIER1_DIR = os.path.join(PROJECT_ROOT, 'cycles', 'cycle_final_20261202', '04_Simulations_Tier1')
SKIN_DIR = os.path.join(PROJECT_ROOT, 'cycles', 'cycle_final_20261202', '03_Skin_Mesh')
OUT_DIR = os.path.join(PROJECT_ROOT, 'cycles', 'cycle_final_20261202', '05_Verification_Tier2')
ABAQUS = os.environ.get('ABAQUS_BAT', 'abaqus')
SIMPIPE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '09_pipeline', 'job_queue.py')

GLOBAL_JOB = 'final_diamond_graded_24_36'
H = 0.20
CELL = 10.0
K = 2.0 * math.pi / CELL
YIELD_MPA = 882.528


def eval_diamond(x, y, z):
    sx, cx = np.sin(x), np.cos(x)
    sy, cy = np.sin(y), np.cos(y)
    sz, cz = np.sin(z), np.cos(z)
    return sx * sy * sz + sx * cy * cz + cx * sy * cz + cx * cy * sz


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


def graded_rho_24_36(px, pz):
    w_hot = smooth_box_weight(px, pz, 100.0, 121.0, 22.0, 75.0, 2.0)
    return np.clip(0.24 + w_hot * (0.36 - 0.24), 0.24, 0.36)


def trilinear_u(u8, xi, eta, zeta):
    w = np.array([
        (1 - xi) * (1 - eta) * (1 - zeta),
        xi * (1 - eta) * (1 - zeta),
        xi * eta * (1 - zeta),
        (1 - xi) * eta * (1 - zeta),
        (1 - xi) * (1 - eta) * zeta,
        xi * (1 - eta) * zeta,
        xi * eta * zeta,
        (1 - xi) * eta * zeta,
    ], dtype=np.float64)
    return np.dot(w, u8)


def build_and_solve_submodel(name, half_w, etype, center_xyz, global_data):
    cx, cy, cz = center_xyz
    bx0 = round((cx - half_w) / H) * H
    bx1 = round((cx + half_w) / H) * H
    by0 = round((cy - half_w) / H) * H
    by1 = round((cy + half_w) / H) * H
    bz0 = round((cz - half_w) / H) * H
    bz1 = round((cz + half_w) / H) * H

    nx = int(round((bx1 - bx0) / H))
    ny = int(round((by1 - by0) / H))
    nz = int(round((bz1 - bz0) / H))
    xc = bx0 + (np.arange(nx) + 0.5) * H
    yc = by0 + (np.arange(ny) + 0.5) * H
    zc = bz0 + (np.arange(nz) + 0.5) * H

    # Rasterize SKIN tets inside box -> in_skin
    in_skin = np.zeros((nx, ny, nz), dtype=bool)
    skin_box_tets = []
    for p4, u4 in global_data['skin_tets']:
        lo, hi = p4.min(0), p4.max(0)
        if hi[0] < bx0 or lo[0] > bx1 or hi[1] < by0 or lo[1] > by1 or hi[2] < bz0 or lo[2] > bz1:
            continue
        skin_box_tets.append((p4, u4))
        i0, i1 = int(max(0, math.floor((lo[0] - bx0) / H))), int(min(nx, math.ceil((hi[0] - bx0) / H)))
        j0, j1 = int(max(0, math.floor((lo[1] - by0) / H))), int(min(ny, math.ceil((hi[1] - by0) / H)))
        k0, k1 = int(max(0, math.floor((lo[2] - bz0) / H))), int(min(nz, math.ceil((hi[2] - bz0) / H)))
        if i1 <= i0 or j1 <= j0 or k1 <= k0:
            continue
        Tm = np.array([p4[1] - p4[0], p4[2] - p4[0], p4[3] - p4[0]]).T
        if abs(np.linalg.det(Tm)) < 1e-12:
            continue
        gr = np.stack(np.meshgrid(xc[i0:i1], yc[j0:j1], zc[k0:k1], indexing='ij'), -1)
        q = (gr - p4[0]).dot(np.linalg.inv(Tm).T)
        in_skin[i0:i1, j0:j1, k0:k1] |= (q >= -1e-6).all(-1) & (q.sum(-1) <= 1.0 + 1e-6)

    # Rasterize cavity tets inside box -> in_core (priority: skin wins overlap cleanly)
    in_core = np.zeros((nx, ny, nz), dtype=bool)
    for t_tet in global_data['core_tets']:
        lo, hi = t_tet.min(0), t_tet.max(0)
        if hi[0] < bx0 or lo[0] > bx1 or hi[1] < by0 or lo[1] > by1 or hi[2] < bz0 or lo[2] > bz1:
            continue
        i0, i1 = int(max(0, math.floor((lo[0] - bx0) / H))), int(min(nx, math.ceil((hi[0] - bx0) / H)))
        j0, j1 = int(max(0, math.floor((lo[1] - by0) / H))), int(min(ny, math.ceil((hi[1] - by0) / H)))
        k0, k1 = int(max(0, math.floor((lo[2] - bz0) / H))), int(min(nz, math.ceil((hi[2] - bz0) / H)))
        if i1 <= i0 or j1 <= j0 or k1 <= k0:
            continue
        Tm = np.array([t_tet[1] - t_tet[0], t_tet[2] - t_tet[0], t_tet[3] - t_tet[0]]).T
        if abs(np.linalg.det(Tm)) < 1e-12:
            continue
        gr = np.stack(np.meshgrid(xc[i0:i1], yc[j0:j1], zc[k0:k1], indexing='ij'), -1)
        q = (gr - t_tet[0]).dot(np.linalg.inv(Tm).T)
        in_core[i0:i1, j0:j1, k0:k1] |= (q >= -1e-6).all(-1) & (q.sum(-1) <= 1.0 + 1e-6)
    in_core &= (~in_skin)

    # Evaluate graded Diamond in_core
    f_ref = global_data['f_ref']
    ci, cj, ck = np.where(in_core)
    px, py, pz = xc[ci], yc[cj], zc[ck]
    rho_c = graded_rho_24_36(px, pz)
    th_c = f_ref[np.clip((rho_c * (len(f_ref) - 1)).astype(int), 0, len(f_ref) - 1)]
    keep_lat_vox = np.abs(eval_diamond(K * px, K * py, K * pz)) <= th_c
    in_lat = np.zeros((nx, ny, nz), dtype=bool)
    in_lat[ci[keep_lat_vox], cj[keep_lat_vox], ck[keep_lat_vox]] = True

    solid = in_skin | in_lat
    lbl, nc = ndimage.label(solid, structure=ndimage.generate_binary_structure(3, 1))
    # Keep components >= 20 voxels touching cut faces OR largest cluster
    cnts = np.bincount(lbl.ravel())
    keep_c = set()
    if nc > 0:
        largest = int(np.argmax(cnts[1:])) + 1
        keep_c.add(largest)
        # Also keep any >=20 vox component touching cut boundary faces
        faces_lbls = np.unique(np.concatenate([
            lbl[0, :, :].ravel(), lbl[-1, :, :].ravel(),
            lbl[:, 0, :].ravel(), lbl[:, -1, :].ravel(),
            lbl[:, :, 0].ravel(), lbl[:, :, -1].ravel(),
        ]))
        for cid in faces_lbls:
            if cid > 0 and cnts[cid] >= 20:
                keep_c.add(int(cid))
    kmask = np.zeros(nc + 1, dtype=bool)
    for cid in keep_c:
        kmask[cid] = True
    solid = kmask[lbl]
    in_skin &= solid
    in_lat &= solid

    ki, kj, kk = np.where(solid)
    n_elems = int(len(ki))
    used = np.zeros((nx + 1, ny + 1, nz + 1), dtype=bool)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                used[dx:nx + dx, dy:ny + dy, dz:nz + dz] |= solid
    ui, uj, uk = np.nonzero(used)
    n_nodes = int(len(ui))
    nmap = np.full((nx + 1, ny + 1, nz + 1), -1, dtype=np.int64)
    nids = 1 + np.arange(n_nodes, dtype=np.int64)
    nmap[ui, uj, uk] = nids
    n_xyz = np.column_stack([bx0 + ui * H, by0 + uj * H, bz0 + uk * H])

    c3d8_off = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
    conn = np.column_stack([nmap[ki + dx, kj + dy, kk + dz] for dx, dy, dz in c3d8_off])
    is_lat_el = in_lat[ki, kj, kk]
    eids_lat = 1 + np.nonzero(is_lat_el)[0]
    eids_skin = 1 + np.nonzero(~is_lat_el)[0]

    # Driven nodes on the 6 box cut faces
    is_drv = (ui == 0) | (ui == nx) | (uj == 0) | (uj == ny) | (uk == 0) | (uk == nz)
    drv_idx = np.nonzero(is_drv)[0]

    # Spatial hash for global skin tets & global lattice hexes
    G = 2.0
    t_grid = {}
    for idx_t, (p4, u4) in enumerate(skin_box_tets):
        lo, hi = p4.min(0), p4.max(0)
        for a in range(int(math.floor(lo[0] / G)), int(math.floor(hi[0] / G)) + 1):
            for b in range(int(math.floor(lo[1] / G)), int(math.floor(hi[1] / G)) + 1):
                for c in range(int(math.floor(lo[2] / G)), int(math.floor(hi[2] / G)) + 1):
                    t_grid.setdefault((a, b, c), []).append(idx_t)

    lat_box_hex = []
    h_grid = {}
    for p8, u8 in global_data['lat_hex']:
        lo, hi = p8.min(0), p8.max(0)
        if hi[0] < bx0 - 1.0 or lo[0] > bx1 + 1.0 or hi[1] < by0 - 1.0 or lo[1] > by1 + 1.0 or hi[2] < bz0 - 1.0 or lo[2] > bz1 + 1.0:
            continue
        idx_h = len(lat_box_hex)
        lat_box_hex.append((lo, hi, p8, u8))
        for a in range(int(math.floor(lo[0] / G)), int(math.floor(hi[0] / G)) + 1):
            for b in range(int(math.floor(lo[1] / G)), int(math.floor(hi[1] / G)) + 1):
                for c in range(int(math.floor(lo[2] / G)), int(math.floor(hi[2] / G)) + 1):
                    h_grid.setdefault((a, b, c), []).append(idx_h)

    all_box_elems_fallback = [(p4.mean(0), p4, u4, 'tet') for p4, u4 in skin_box_tets] + [
        (0.5 * (lo + hi), p8, u8, 'hex') for lo, hi, p8, u8 in lat_box_hex
    ]

    bc_lines = []
    n_hex_hit, n_tet_hit, n_extrap = 0, 0, 0
    for d_i in drv_idx:
        pt = n_xyz[d_i]
        nid_d = int(nids[d_i])
        cell = tuple(int(math.floor(pt[k] / G)) for k in range(3))
        u_interp = None
        # 1. Check global LATTICE hex exact containment
        for ih in h_grid.get(cell, ()):
            lo, hi, p8, u8 = lat_box_hex[ih]
            if (pt >= lo - 1e-6).all() and (pt <= hi + 1e-6).all():
                xi = np.clip((pt[0] - lo[0]) / max(hi[0] - lo[0], 1e-9), 0.0, 1.0)
                eta = np.clip((pt[1] - lo[1]) / max(hi[1] - lo[1], 1e-9), 0.0, 1.0)
                zeta = np.clip((pt[2] - lo[2]) / max(hi[2] - lo[2], 1e-9), 0.0, 1.0)
                u_interp = trilinear_u(u8, xi, eta, zeta)
                n_hex_hit += 1
                break
        # 2. Check global SKIN tet exact containment
        if u_interp is None:
            best_tet = None
            for it in t_grid.get(cell, ()):
                p4, u4 = skin_box_tets[it]
                Tm = np.array([p4[1] - p4[0], p4[2] - p4[0], p4[3] - p4[0]]).T
                try:
                    q = np.linalg.solve(Tm, pt - p4[0])
                except np.linalg.LinAlgError:
                    continue
                lam = np.array([1.0 - q.sum(), q[0], q[1], q[2]])
                out_m = -lam.min()
                if best_tet is None or out_m < best_tet[0]:
                    best_tet = (out_m, lam, u4)
                if out_m <= 1e-6:
                    break
            if best_tet is not None and best_tet[0] <= 0.25:
                u_interp = np.dot(best_tet[1], best_tet[2])
                if best_tet[0] <= 1e-6:
                    n_tet_hit += 1
                else:
                    n_extrap += 1
        # 3. Nearest centroid fallback
        if u_interp is None:
            best_d, best_obj = 1e30, None
            for cen, p_obj, u_obj, kind_o in all_box_elems_fallback:
                d2 = float(((pt - cen) ** 2).sum())
                if d2 < best_d:
                    best_d, best_obj = d2, (p_obj, u_obj, kind_o)
            p_obj, u_obj, kind_o = best_obj
            if kind_o == 'hex':
                lo, hi = p_obj.min(0), p_obj.max(0)
                xi = np.clip((pt[0] - lo[0]) / max(hi[0] - lo[0], 1e-9), 0.0, 1.0)
                eta = np.clip((pt[1] - lo[1]) / max(hi[1] - lo[1], 1e-9), 0.0, 1.0)
                zeta = np.clip((pt[2] - lo[2]) / max(hi[2] - lo[2], 1e-9), 0.0, 1.0)
                u_interp = trilinear_u(u_obj, xi, eta, zeta)
            else:
                try:
                    Tm = np.array([p_obj[1] - p_obj[0], p_obj[2] - p_obj[0], p_obj[3] - p_obj[0]]).T
                    q = np.linalg.solve(Tm, pt - p_obj[0])
                    lam = np.array([1.0 - q.sum(), q[0], q[1], q[2]])
                    u_interp = np.dot(lam, u_obj)
                except np.linalg.LinAlgError:
                    u_interp = u_obj.mean(axis=0)
            n_extrap += 1
        for d in range(3):
            bc_lines.append('%d, %d, %d, %.6e' % (nid_d, d + 1, d + 1, u_interp[d]))

    inp_path = os.path.join(OUT_DIR, name + '.inp')
    w = [
        '*Heading',
        'Tier-2 h=%.2fmm %s box +-%.1fmm around [%.2f, %.2f, %.2f]' % (H, etype, half_w, cx, cy, cz),
        '*Node',
    ]
    w += ['%d, %.5f, %.5f, %.5f' % (nid, x, y, z) for nid, (x, y, z) in zip(nids, n_xyz)]
    w.append('*Element, type=%s, elset=ALLV' % etype)
    w += ['%d, %s' % (1 + ie, ', '.join(str(int(v)) for v in row)) for ie, row in enumerate(conn)]
    for ename, arr in (('SKIN_V', eids_skin), ('LATTICE_V', eids_lat)):
        if len(arr):
            w.append('*Elset, elset=%s' % ename)
            w += [', '.join(str(int(v)) for v in arr[k0:k0 + 16]) for k0 in range(0, len(arr), 16)]
    w += [
        '*Material, name=TI64', '*Elastic', '113763., 0.35', '*Density', '4.43e-09',
        '*Solid Section, elset=ALLV, material=TI64', ',',
        '*Step, name=SUB, nlgeom=NO, solver=ITERATIVE', '*Static', '1., 1., 1e-05, 1.',
        '*Boundary',
    ] + bc_lines + ['*Output, field', '*Node Output', 'U', '*Element Output', 'S, EVOL', '*End Step']
    open(inp_path, 'w').write('\n'.join(w) + '\n')
    print('%s: elems=%d (skin=%d, lat=%d), nodes=%d, driven=%d (hex=%d, tet=%d, extrap=%d)' % (
        name, n_elems, len(eids_skin), len(eids_lat), n_nodes, len(drv_idx), n_hex_hit, n_tet_hit, n_extrap))

    os.chdir(OUT_DIR)
    rc = subprocess.call('"%s" job=%s input=%s.inp cpus=4 memory=13gb interactive' % (ABAQUS, name, name), shell=True)
    subprocess.call(['python', SIMPIPE, 'clean', '.'])
    if rc != 0:
        raise RuntimeError('Submodel solve failed: ' + name)

    # Post-process LATTICE_V both full box and interior core (>= 1.5 mm from cut faces)
    odb = openOdb(os.path.join(OUT_DIR, name + '.odb'), readOnly=True)
    inst = odb.rootAssembly.instances['PART-1-1']
    fr = odb.steps['SUB'].frames[-1]
    sub_lat = fr.fieldOutputs['S'].getSubset(region=inst.elementSets['LATTICE_V'])

    # Interior LATTICE_V elements: element center >= 1.5 mm inside each of the 6 cut faces
    ecx = bx0 + (ki + 0.5) * H
    ecy = by0 + (kj + 0.5) * H
    ecz = bz0 + (kk + 0.5) * H
    int_mask_all = (
        (ecx >= bx0 + 1.5) & (ecx <= bx1 - 1.5) &
        (ecy >= by0 + 1.5) & (ecy <= by1 - 1.5) &
        (ecz >= bz0 + 1.5) & (ecz <= bz1 - 1.5)
    )
    lat_int_eids = set(int(1 + idx_e) for idx_e in np.nonzero(is_lat_el & int_mask_all)[0])
    el_max_all = {}
    el_max_int = {}
    for v in sub_lat.values:
        m = float(v.mises)
        el = int(v.elementLabel)
        if el not in el_max_all or m > el_max_all[el]:
            el_max_all[el] = m
        if el in lat_int_eids:
            if el not in el_max_int or m > el_max_int[el]:
                el_max_int[el] = m
    odb.close()

    arr_int = np.array(list(el_max_int.values()), dtype=np.float64)
    pk_eid = max(el_max_int, key=el_max_int.get)
    pk_xyz = [round(float(bx0 + (ki[pk_eid - 1] + 0.5) * H), 3),
              round(float(by0 + (kj[pk_eid - 1] + 0.5) * H), 3),
              round(float(bz0 + (kk[pk_eid - 1] + 0.5) * H), 3)]
    res = {
        'job': name,
        'etype': etype,
        'half_width_mm': half_w,
        'h_mm': H,
        'total_elems': n_elems,
        'lat_elems_all': int(len(eids_lat)),
        'lat_elems_interior': int(len(arr_int)),
        'skin_elems': int(len(eids_skin)),
        'driven_nodes': int(len(drv_idx)),
        'lat_int_max_MPa': round(float(arr_int.max()), 3),
        'lat_int_p999_MPa': round(float(np.percentile(arr_int, 99.9)), 3),
        'lat_int_p99_MPa': round(float(np.percentile(arr_int, 99.0)), 3),
        'lat_int_SF_raw': round(YIELD_MPA / float(arr_int.max()), 4),
        'lat_int_SF_p999': round(YIELD_MPA / float(np.percentile(arr_int, 99.9)), 4),
        'peak_interior_xyz': pk_xyz,
        'lat_all_max_MPa': round(float(max(el_max_all.values())), 3),
    }
    print('  SUB RESULT %s -> int_max=%.2f MPa (SF=%.4f) | int_p99.9=%.2f (SF=%.4f) | at %s' % (
        name, res['lat_int_max_MPa'], res['lat_int_SF_raw'],
        res['lat_int_p999_MPa'], res['lat_int_SF_p999'], pk_xyz))
    return res


def main():
    if not os.path.exists(OUT_DIR):
        os.makedirs(OUT_DIR)
    vj = json.load(open(os.path.join(TIER1_DIR, GLOBAL_JOB + '_verify.json')))
    center = vj['stress_and_sf']['LATTICE-1']['peak']['approx_xyz']
    print('Hotspot center from %s: %s' % (GLOBAL_JOB, center))

    # Extract global ODB displacements + elements inside +-13 mm outer envelope
    cx, cy, cz = center
    odb = openOdb(os.path.join(TIER1_DIR, GLOBAL_JOB + '.odb'), readOnly=True)
    fr = odb.steps['Load'].frames[-1]
    u_field = fr.fieldOutputs['U']

    def get_inst_data(inst_name, is_tet):
        inst = odb.rootAssembly.instances[inst_name]
        u_map = {v.nodeLabel: [float(v.data[0]), float(v.data[1]), float(v.data[2])]
                 for v in u_field.getSubset(region=inst).values}
        coord = {nd.label: [float(nd.coordinates[0]), float(nd.coordinates[1]), float(nd.coordinates[2])]
                 for nd in inst.nodes}
        out = []
        for el in inst.elements:
            cids = el.connectivity[:4] if is_tet else el.connectivity
            pts = np.array([coord[nid] for nid in cids], dtype=np.float64)
            lo, hi = pts.min(0), pts.max(0)
            if hi[0] < cx - 13.0 or lo[0] > cx + 13.0 or hi[1] < cy - 13.0 or lo[1] > cy + 13.0 or hi[2] < cz - 13.0 or lo[2] > cz + 13.0:
                continue
            u_arr = np.array([u_map[nid] for nid in cids], dtype=np.float64)
            out.append((pts, u_arr))
        return out

    skin_tets = get_inst_data('SKIN-1', True)
    lat_hex = get_inst_data('LATTICE-1', False)
    odb.close()

    rng = np.random.RandomState(0).uniform(0.0, 2.0 * math.pi, (3, 400000))
    f_ref = np.sort(np.abs(eval_diamond(rng[0], rng[1], rng[2])))
    core_tets = np.load(os.path.join(SKIN_DIR, 'core_tets.npy'))

    global_data = {
        'skin_tets': skin_tets,
        'lat_hex': lat_hex,
        'core_tets': core_tets,
        'f_ref': f_ref,
    }
    print('Cached global submodel neighborhood: skin_tets=%d, lat_hex=%d' % (len(skin_tets), len(lat_hex)))

    cases = [
        ('sub_h020_box7_c3d8', 7.0, 'C3D8'),
        ('sub_h020_box10_c3d8', 10.0, 'C3D8'),
        ('sub_h020_box7_c3d8i', 7.0, 'C3D8I'),
    ]
    results = []
    for name, hw, etype in cases:
        results.append(build_and_solve_submodel(name, hw, etype, center, global_data))
    json.dump(results, open(os.path.join(OUT_DIR, 'tier2_submodel_summary.json'), 'w'), indent=2)
    print('Wrote tier2_submodel_summary.json!')


if __name__ == '__main__':
    main()
