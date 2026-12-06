# -*- coding: utf-8 -*-
"""Standalone Cycle: Functionally graded explicit Diamond TPMS voxel lattice inside the cavity,
designed to tie cleanly to the frozen split SKIN mesh (separate SKIN & LATTICE parts).

Design parameters (locked from /grill-me):
  - Topology: Diamond TPMS sheet lattice, unit cell L = 9.5 mm
  - Smooth 3-zone grading rho(x, z) in [0.18, 0.38] with ~2.0 mm cosine transition:
      * Arm-root bend box B (x in [100, 121], z in [22, 75]): rho = 0.38 (w = 0.964 mm)
      * Unloaded bolt base block (x <= 60, z <= 35):         rho = 0.18 (w = 0.457 mm > 0.45 mm)
      * Remaining mid-arm / bore transition cavity:         rho = 0.25 (w = 0.634 mm)
  - Voxel resolution: h = 0.45 mm (fast run, < 15 GB transient scratch, ~300 MB kept, >= 75 GB D: free gate)
  - Separate SKIN and LATTICE parts in the .inp so ODB visualisation can toggle skin vs. lattice

Run (after placing/pointing C8_SKIN to the improved frozen skin_mesh folder):
  abaqus python build_graded_diamond.py
Env overrides:
  C8_SKIN (skin_mesh_part), C8_H (0.45), C8_CELL (9.5), RHO_HOT (0.38), RHO_MID (0.25), RHO_BASE (0.18),
  BLEND_MM (2.0), C8_SOLVER (ITERATIVE), C8_MAX_DOF (7.0e6), C8_CHECK_ONLY (0|1)
"""
from __future__ import print_function
import json
import math
import os
import sys
import numpy as np
from scipy import ndimage

ROOT = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle8_real_lattice'
OUT = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond'
_skin_env = os.environ.get('C8_SKIN', os.path.join(OUT, 'skin_mesh_clean'))
SKIN = _skin_env if os.path.isabs(_skin_env) else os.path.join(ROOT, _skin_env)
HALF = os.environ.get('C8_HALF', '0') == '1'
CELL = float(os.environ.get('C8_CELL', '10.0'))
H = float(os.environ.get('C8_H', '0.45'))
RHO_HOT = float(os.environ.get('RHO_HOT', '0.36'))
RHO_MID = float(os.environ.get('RHO_MID', '0.24'))
RHO_BASE = float(os.environ.get('RHO_BASE', '0.20'))
BLEND_MM = float(os.environ.get('BLEND_MM', '2.0'))
TIE_TOL = float(os.environ.get('C8_TIE_TOL', '0.6'))
SOLVER = os.environ.get('C8_SOLVER', 'ITERATIVE').upper()
MAX_DOF = float(os.environ.get('C8_MAX_DOF', '7.0e6'))
CHECK_ONLY = os.environ.get('C8_CHECK_ONLY', '0') == '1'
FORCE = np.array([4000.0, 0.0, -4000.0])
OFFSET = 10000000
K = 2.0 * math.pi / CELL

if not os.path.exists(OUT):
    os.makedirs(OUT)


def tpms_diamond(x, y, z):
    sx, cx = np.sin(x), np.cos(x)
    sy, cy = np.sin(y), np.cos(y)
    sz, cz = np.sin(z), np.cos(z)
    return sx * sy * sz + sx * cy * cz + cx * sy * cz + cx * cy * sz


def smooth_box_weight(px, pz, xmin, xmax, zmin, zmax, blend):
    """Smooth [0, 1] weight via signed box distance and cosine ramp over `blend` mm."""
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
    """Calibrate per-voxel |f| cutoff t(rho) from uniform Diamond distribution."""
    rng = np.random.RandomState(0).uniform(0.0, 2.0 * math.pi, (3, 400000))
    f_ref = np.sort(np.abs(tpms_diamond(rng[0], rng[1], rng[2])))
    idx = np.clip((rho_arr * (len(f_ref) - 1)).astype(int), 0, len(f_ref) - 1)
    return f_ref[idx]


# Print wall thickness checks across the three target zones
kw_diamond = 0.267
for label, r_val in [('base', RHO_BASE), ('mid', RHO_MID), ('hot_boxB', RHO_HOT)]:
    w_est = kw_diamond * r_val * CELL
    print('Zone %-8s: rho=%.2f, L=%.1f mm -> wall ~%.3f mm (%.2f voxels at h=%.2f)' % (
        label, r_val, CELL, w_est, w_est / H, H))
assert kw_diamond * RHO_BASE * CELL >= H, 'Base wall thinner than 1 voxel at h=%.2f!' % H

# Load cavity tets and build voxel mask
ctet = np.load(os.path.join(SKIN, 'core_tets.npy'))
lo = ctet.reshape(-1, 3).min(0) - H
ny_half = int(math.ceil((max(abs(ctet[..., 1].min()), ctet[..., 1].max()) + H) / H))
lo[1] = 0.0 if HALF else -ny_half * H
n = np.ceil((ctet.reshape(-1, 3).max(0) + H - lo) / H).astype(int)
n[1] = ny_half if HALF else 2 * ny_half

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
    m_tet = (q >= -1e-6).all(-1) & (q.sum(-1) <= 1.0 + 1e-6)
    inside[a[0]:b[0], a[1]:b[1], a[2]:b[2]] |= m_tet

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

# 6-neighbour connected-component filter to keep main connected lattice only
lbl, n_comp = ndimage.label(solid, structure=ndimage.generate_binary_structure(3, 1))
if n_comp > 1:
    counts = np.bincount(lbl.ravel())[1:]
    keep_lbl = int(np.argmax(counts)) + 1
    solid = (lbl == keep_lbl)
n_kept = int(solid.sum())
dropped = n_raw - n_kept
drop_pct = 100.0 * dropped / max(n_raw, 1)
print('Graded Diamond voxels: raw=%d kept=%d dropped=%d (%.3f %%)' % (n_raw, n_kept, dropped, drop_pct))
assert drop_pct < 2.0, 'Island drop %.2f %% exceeds 2 %% threshold!' % drop_pct

# Compute unique corner nodes on 3D boolean grid, C3D8 connectivity, and DOF estimate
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
skin_stats = json.load(open(os.path.join(SKIN, 'skin_stats.json')))
n_dof = 3 * (int(skin_stats['skin_nodes']) + n_lat_nodes)
print('Estimated DOF: %.2f M (max %.2f M)' % (n_dof / 1e6, MAX_DOF / 1e6))
assert n_dof <= MAX_DOF, 'Estimated DOF %.2fM exceeds cap!' % (n_dof / 1e6)

skin_mass_kg = round(float(skin_stats['skin_vol_mm3']) * 4.43e-6, 5)
lat_mass_kg = round(float(n_kept) * (H ** 3) * 4.43e-6, 5)
j0 = int(round((0.0 - lo[1]) / H))
np.savez_compressed(
    os.path.join(OUT, 'graded_diamond_halfcut.npz'),
    solid=solid[:, j0, :], inside=inside[:, j0, :], x0=lo[0], z0=lo[2], h=H,
)

summary = {
    'topology': 'diamond_graded',
    'type': 'diamond_graded',
    'cell_mm': CELL,
    'h_mm': H,
    'rho_hot': RHO_HOT,
    'rho_mid': RHO_MID,
    'rho_base': RHO_BASE,
    'blend_mm': BLEND_MM,
    'mean_target_rho': round(float(rho_vox.mean()), 4),
    'achieved_rho_kept': round(float(n_kept) / float(len(px)), 4),
    'cavity_vol_mm3': round(float(len(px)) * (H ** 3), 1),
    'voxels_raw': n_raw,
    'voxels_kept': n_kept,
    'islands_dropped': dropped,
    'islands_drop_pct': round(drop_pct, 4),
    'lattice_nodes': n_lat_nodes,
    'lattice_vol_mm3': round(float(n_kept) * (H ** 3), 2),
    'lattice_mass_kg': lat_mass_kg,
    'skin_mass_kg': skin_mass_kg,
    'est_total_mass_kg': round(skin_mass_kg + lat_mass_kg, 5),
    'skin_elems': int(skin_stats['skin_elems']),
    'skin_nodes': int(skin_stats['skin_nodes']),
    'est_total_dof': n_dof,
    'half_model': HALF,
    'solver': SOLVER,
    'skin_dir': SKIN,
}
json.dump(summary, open(os.path.join(OUT, 'graded_diamond_stats.json'), 'w'), indent=2)

if CHECK_ONLY:
    print('C8_CHECK_ONLY=1 complete; wrote graded_diamond_stats.json')
    sys.exit(0)

# Write full Abaqus .inp referencing frozen SKIN and separate LATTICE part
inp_out = os.path.join(OUT, 'graded_diamond_L10_h045.inp')
skin_inp = os.path.join(SKIN, 'skin_mesh.inp')
n_shape = (n[0] + 1, n[1] + 1, n[2] + 1)
node_map = np.full(n_shape, -1, dtype=np.int64)
node_ids = OFFSET + 1 + np.arange(n_lat_nodes, dtype=np.int64)
node_map[grid_nodes[:, 0], grid_nodes[:, 1], grid_nodes[:, 2]] = node_ids

n_xyz = np.column_stack([
    lo[0] + grid_nodes[:, 0] * H,
    lo[1] + grid_nodes[:, 1] * H,
    lo[2] + grid_nodes[:, 2] * H,
])
# C3D8 Abaqus local ordering: (0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1)
c3d8_off = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
conn = np.column_stack([node_map[ki + dx, kj + dy, kk2 + dz] for dx, dy, dz in c3d8_off])
assert (conn > OFFSET).all(), 'Unmapped C3D8 node index found!'

# Tie slave lattice nodes within TIE_TOL of skin inner surface nodes
from scipy.spatial import cKDTree
skin_lines = open(skin_inp, 'r').readlines()
skin_node_coords = []
in_node = False
for ln in skin_lines:
    s = ln.strip()
    if s.startswith('*'):
        in_node = s.upper().startswith('*NODE')
        continue
    if in_node and s:
        p = s.split(',')
        skin_node_coords.append([float(p[1]), float(p[2]), float(p[3])])
tree = cKDTree(np.array(skin_node_coords))
d_min, _ = tree.query(n_xyz)
tie_nodes = np.sort(node_ids[d_min <= TIE_TOL])
ring_n = int(skin_stats.get('ring_nodes', 1558))
f_node = (0.5 if HALF else 1.0) * FORCE / float(ring_n)

with open(inp_out, 'w') as fp:
    fp.write('*Heading\n')
    fp.write('Graded Diamond L=%.1f mm h=%.2f mm standalone cycle, tied to frozen skin\n' % (CELL, H))
    fp.write('*Part, name=SKIN\n')
    fp.write(open(skin_inp, 'r').read())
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
    if HALF:
        sym_nodes = np.sort(node_ids[np.abs(n_xyz[:, 1]) < 1e-6])
        fp.write('*Nset, nset=LAT_SYM\n')
        for k0 in range(0, len(sym_nodes), 16):
            fp.write(', '.join(str(int(v)) for v in sym_nodes[k0:k0 + 16]) + '\n')
    fp.write('*Surface, type=NODE, name=LAT_SLAVE\nLAT_TIE, 1.\n')
    fp.write('*Solid Section, elset=LATTICE, material=TI64\n,\n*End Part\n')
    fp.write('*Assembly, name=Assembly\n')
    fp.write('*Instance, name=SKIN-1, part=SKIN\n*End Instance\n')
    fp.write('*Instance, name=LATTICE-1, part=LATTICE\n*End Instance\n')
    fp.write('*Tie, name=SKIN_LATTICE, adjust=NO, position tolerance=%.3f\n' % TIE_TOL)
    fp.write('LATTICE-1.LAT_SLAVE, SKIN-1.SKIN_FREE\n')
    fp.write('*End Assembly\n')
    fp.write('*Material, name=TI64\n*Elastic\n113763., 0.35\n*Density\n4.43e-09\n')
    fp.write('*Boundary\nSKIN-1.BOLT_NODES, ENCASTRE\n')
    if HALF:
        fp.write('SKIN-1.SYM_NODES, 2, 2\nLATTICE-1.LAT_SYM, 2, 2\n')
    fp.write('*Step, name=Load, nlgeom=NO%s\n' % (', solver=ITERATIVE' if SOLVER == 'ITERATIVE' else ''))
    fp.write('*Static\n')
    fp.write('*Cload\nSKIN-1.RING_NODES, 1, %.6e\nSKIN-1.RING_NODES, 3, %.6e\n' % (f_node[0], f_node[2]))
    fp.write('*Output, field\n*Node Output\nU, RF\n*Element Output\nS, EVOL\n*End Step\n')

print('Wrote', inp_out, '| Tie slave nodes:', len(tie_nodes))
