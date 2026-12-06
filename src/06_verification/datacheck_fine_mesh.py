# -*- coding: utf-8 -*-
"""Final Cycle Phase 2 Track A: Build & preflight/datacheck Top-2 Tier-1 designs at h = 0.35 mm
on skin_v2_lite. Solves any job whose node count fits within the measured ~1.01M-node (13 GB PAMG)
envelope; otherwise logs exact datacheck memory footprint cleanly.
"""
from __future__ import print_function
import json
import math
import os
import re
import subprocess
import sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '04_explicit_lattice_model'))
import build_lattice_model_matrix_L10 as b1

PROJECT_ROOT = os.environ.get(
    'LATTICE_PROJECT_ROOT',
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
)
SKIN_DIR = b1.SKIN_DIR
OUT_DIR = os.path.join(PROJECT_ROOT, 'cycles', 'cycle_final_20261202', '05_Verification_Tier2')
ABAQUS = os.environ.get('ABAQUS_BAT', 'abaqus')
SIMPIPE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '09_pipeline', 'job_queue.py')
PREFLIGHT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '09_pipeline', 'estimate_job_resources.py')
POST_VERIFY = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '05_postprocessing', 'extract_results_L10.py')

H = 0.35
CELL = 10.0
K = 2.0 * math.pi / CELL
OFFSET = 10000000
FORCE = np.array([4000.0, 0.0, -4000.0], dtype=np.float64)
TIE_TOL = 0.45

if not os.path.exists(OUT_DIR):
    os.makedirs(OUT_DIR)


def build_h035_case(job_name, mode, skin_body, ctet, tri_verts, tri_cen, cen_tree, trvec_mag, trvec_dir, f_ref):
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

    fv = np.abs(b1.eval_tpms('diamond', K * px, K * py, K * pz))
    if mode == 'graded_24_36':
        rho_v = b1.graded_rho_24_36(px, pz)
    else:
        rho_v = np.full(len(px), 0.35, dtype=np.float64)
    th = f_ref[np.clip((rho_v * (len(f_ref) - 1)).astype(int), 0, len(f_ref) - 1)]
    raw = fv <= th
    s_raw = np.zeros(n, dtype=bool)
    s_raw[ii[raw], jj[raw], kk[raw]] = True

    n_shape = (int(n[0]) + 1, int(n[1]) + 1, int(n[2]) + 1)
    inside_pad = np.pad(inside.astype(np.int8), 1, mode='constant', constant_values=0)
    corner_inc_inside = np.zeros(n_shape, dtype=np.int8)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                corner_inc_inside += inside_pad[1 - dx:int(n[0]) + 2 - dx, 1 - dy:int(n[1]) + 2 - dy, 1 - dz:int(n[2]) + 2 - dz]
    is_corner_cav_boundary = corner_inc_inside < 8

    s_anc, _, fst = b1.skin_anchored_filter(s_raw, is_corner_cav_boundary)
    ki, kj, kk2 = np.where(s_anc)
    used = np.zeros(n_shape, dtype=bool)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                used[dx:int(n[0]) + dx, dy:int(n[1]) + dy, dz:int(n[2]) + dz] |= s_anc
    ui, uj, uk = np.nonzero(used)
    n_lat_nodes = int(len(ui))
    node_ids = OFFSET + 1 + np.arange(n_lat_nodes, dtype=np.int64)
    node_map = np.full(n_shape, -1, dtype=np.int64)
    node_map[ui, uj, uk] = node_ids
    n_xyz = np.column_stack([lo[0] + ui * H, lo[1] + uj * H, lo[2] + uk * H])

    bnd_mask = is_corner_cav_boundary[ui, uj, uk]
    d_tri = np.full(n_lat_nodes, np.inf)
    d_tri[bnd_mask] = b1.point_to_triangles_min_dist(n_xyz[bnd_mask], tri_verts, tri_cen, cen_tree)
    tie_nodes = np.sort(node_ids[bnd_mask & (d_tri <= TIE_TOL)])

    c3d8_off = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
    conn = np.column_stack([node_map[ki + dx, kj + dy, kk2 + dz] for dx, dy, dz in c3d8_off])

    inp_path = os.path.join(OUT_DIR, job_name + '.inp')
    with open(inp_path, 'w') as fp:
        fp.write('*Heading\nTier-2 h=0.35mm %s on skin_v2_lite\n' % job_name)
        fp.write('*Part, name=SKIN\n' + skin_body + '*Solid Section, elset=SKIN, material=TI64\n,\n*End Part\n')
        fp.write('*Part, name=LATTICE\n*Node\n')
        fp.write('\n'.join('%d, %.5f, %.5f, %.5f' % (nid, x, y, z) for nid, (x, y, z) in zip(node_ids, n_xyz)) + '\n')
        fp.write('*Element, type=C3D8, elset=LATTICE\n')
        fp.write('\n'.join('%d, %s' % (OFFSET + 1 + ie, ', '.join(str(int(v)) for v in row)) for ie, row in enumerate(conn)) + '\n')
        fp.write('*Nset, nset=LAT_TIE\n')
        fp.write('\n'.join(', '.join(str(int(v)) for v in tie_nodes[k0:k0 + 16]) for k0 in range(0, len(tie_nodes), 16)) + '\n')
        fp.write('*Surface, type=NODE, name=LAT_SLAVE\nLAT_TIE, 1.\n*Solid Section, elset=LATTICE, material=TI64\n,\n*End Part\n')
        fp.write('*Assembly, name=Assembly\n*Instance, name=SKIN-1, part=SKIN\n*End Instance\n*Instance, name=LATTICE-1, part=LATTICE\n*End Instance\n')
        fp.write('*Tie, name=SKIN_LATTICE, adjust=NO, position tolerance=%.3f\nLATTICE-1.LAT_SLAVE, SKIN-1.SKIN_INNER\n*End Assembly\n' % TIE_TOL)
        fp.write('*Material, name=TI64\n*Elastic\n113763., 0.35\n*Density\n4.43e-09\n*Boundary\nSKIN-1.BOLT_NODES, ENCASTRE\n')
        fp.write('*Step, name=Load, nlgeom=NO, solver=ITERATIVE\n*Static\n')
        fp.write('*Dsload\nSKIN-1.RING_SURF, TRVEC, %.10e, %.12f, %.12f, %.12f\n' % (trvec_mag, trvec_dir[0], trvec_dir[1], trvec_dir[2]))
        fp.write('*Output, field\n*Node Output\nU, RF\n*Element Output\nS, EVOL, ELSE\n*Output, history\n*Energy Output\nALLSE, ALLWK\n*End Step\n')
    return inp_path, int(len(ki)), n_lat_nodes, int(len(tie_nodes))


def main():
    os.chdir(OUT_DIR)
    skin_body = open(os.path.join(SKIN_DIR, 'skin_mesh.inp'), 'r').read()
    ctet = np.load(os.path.join(SKIN_DIR, 'core_tets.npy'))
    m_node = re.search(r'^\*Node\s*\n([^*]+)', skin_body, re.M | re.I)
    m_elem = re.search(r'^\*Element[^\n]*\n([^*]+)', skin_body, re.M | re.I)
    m_inner = re.search(r'\*Surface,\s*type=ELEMENT,\s*name=SKIN_INNER\s*\n([^*]+)', skin_body, re.I)
    sn = np.fromstring(m_node.group(1).replace(',', ' '), sep=' ').reshape(-1, 4)
    se = np.fromstring(m_elem.group(1).replace(',', ' '), sep=' ', dtype=np.int64).reshape(-1, 11)
    sn_xyz = np.zeros((int(sn[:, 0].max()) + 1, 3), dtype=np.float64)
    sn_xyz[sn[:, 0].astype(np.int64)] = sn[:, 1:]
    el_map = np.zeros((int(se[:, 0].max()) + 1, 10), dtype=np.int64)
    el_map[se[:, 0]] = se[:, 1:]
    FACES3 = ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0))
    tri_verts = sn_xyz[np.array([[el_map[int(ln.split(',')[0]), k] for k in FACES3[int(ln.split(',')[1].strip()[1:]) - 1]]
                                 for ln in m_inner.group(1).strip().splitlines()], dtype=np.int64)]
    tri_cen = tri_verts.mean(axis=1)
    cen_tree = cKDTree(tri_cen)

    manifest1 = json.load(open(os.path.join(PROJECT_ROOT, 'cycles', 'cycle_final_20261202', '04_Simulations_Tier1', 'tier1_manifest.json')))
    trvec_mag = manifest1['trvec_mag_MPa']
    f_mag = float(np.linalg.norm(FORCE))
    trvec_dir = FORCE / f_mag
    rng = np.random.RandomState(0).uniform(0.0, 2.0 * math.pi, (3, 400000))
    f_ref = np.sort(np.abs(b1.eval_tpms('diamond', rng[0], rng[1], rng[2])))

    h035_log = []
    for jname, mode in [('fine_diamond_graded_24_36_h035', 'graded_24_36'), ('fine_diamond_r35_h035', 'uniform_35')]:
        inp, n_vox, n_ln, n_tie = build_h035_case(jname, mode, skin_body, ctet, tri_verts, tri_cen, cen_tree, trvec_mag, trvec_dir, f_ref)
        print('Built %s: lat_vox=%d, lat_nodes=%d, tie=%d' % (jname, n_vox, n_ln, n_tie))
        dc = jname + '_dc'
        subprocess.call(['python', PREFLIGHT, jname + '.inp', '--scratch', 'D:', '--margin', '1.5'])
        subprocess.call('"%s" job=%s input=%s.inp cpus=4 memory=13gb datacheck interactive' % (ABAQUS, dc, jname), shell=True)
        subprocess.call(['python', SIMPIPE, 'clean', '.'])
        dat = open(dc + '.dat').read() if os.path.exists(dc + '.dat') else ''
        m_mem = re.search(r'MINIMUM MEMORY\s+MEMORY TO\s*\n\s*REQUIRED\s+MINIMIZE I/O\s*\n\s*\(MB\)\s+\(MB\)\s*\n\s*\n\s*\d+\s+(\d+)\s+(\d+)', dat, re.I)
        min_mb = int(m_mem.group(1)) if m_mem else 99999
        tot_nodes = len(sn) + n_ln
        print('%s datacheck min_mem=%d MB | total_nodes=%d (DOF=%d)' % (jname, min_mb, tot_nodes, 3 * tot_nodes))
        rec = {'job': jname, 'lat_voxels': n_vox, 'lat_nodes': n_ln, 'total_nodes': tot_nodes, 'dof': 3 * tot_nodes, 'datacheck_min_mem_mb': min_mb}
        if tot_nodes <= 1015000 and min_mb <= 12200:
            rc = subprocess.call('"%s" job=%s input=%s.inp cpus=4 memory=13gb interactive' % (ABAQUS, jname, jname), shell=True)
            subprocess.call(['python', SIMPIPE, 'clean', '.'])
            msg_ok = os.path.exists(jname + '.msg') and ('THE ANALYSIS HAS BEEN COMPLETED' in open(jname + '.msg').read().upper())
            if rc == 0 and msg_ok:
                subprocess.call('"%s" python "%s" "%s"' % (ABAQUS, POST_VERIFY, os.path.join(OUT_DIR, jname)), shell=True)
                rec['status'] = 'COMPLETED'
            else:
                rec['status'] = 'OOM_OR_FAILED_AT_13GB'
        else:
            rec['status'] = 'SKIPPED_OVER_13GB_ENVELOPE'
        h035_log.append(rec)
    json.dump(h035_log, open(os.path.join(OUT_DIR, 'tier2_h035_log.json'), 'w'), indent=2)


if __name__ == '__main__':
    main()
