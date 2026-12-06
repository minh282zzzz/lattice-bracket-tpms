# -*- coding: utf-8 -*-
"""Cycle 8 step 2: real-geometry TPMS lattice (voxel C3D8) inside the CAD cavity, tied to the frozen skin mesh.

Run:  abaqus python build_lattice_model_uniform_L8.py <gyroid|diamond|iwp|schwarzp>
Env:  C8_RHO (0.25), C8_CELL (8.0 mm), C8_H (0.25 mm voxel), C8_TIE_TOL (0.6 mm), C8_SOLVER (ITERATIVE|DIRECT),
      C8_MAX_DOF (7.0e6), C8_CHECK_ONLY=1 (stop after the checks; write the half-cut preview only)
Writes cycles/cycle8_real_lattice/<type>/c8_<type>.inp (+ _stats.json, _halfcut.npz). Stops before writing the inp if:
  voxel density is off target by >2 %, the walls are < 2 voxels thick, or the model exceeds C8_MAX_DOF.
"""
from __future__ import print_function
import json, math, os, sys
import numpy as np
from scipy import ndimage

T = sys.argv[1]
PROJECT_ROOT = os.environ.get(
    'LATTICE_PROJECT_ROOT',
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
)
ROOT = os.path.join(PROJECT_ROOT, 'cycles', 'cycle8_real_lattice')
SKIN = os.path.join(ROOT, os.environ.get('C8_SKIN', 'skin_mesh'))
HALF = os.environ.get('C8_HALF', '1') == '1'        # 1: y >= 0 half + symmetry BC; 0: full model (needs a full skin mesh)
TAG = os.environ.get('C8_TAG', '')                  # output folder suffix, e.g. '_test'
MIN_WALL_VOX = float(os.environ.get('C8_MIN_WALL_VOX', '2.0'))
RHO = float(os.environ.get('C8_RHO', '0.25'))
CELL = float(os.environ.get('C8_CELL', '8.0'))
H = float(os.environ.get('C8_H', '0.25'))
TIE_TOL = float(os.environ.get('C8_TIE_TOL', '0.6'))
SOLVER = os.environ.get('C8_SOLVER', 'ITERATIVE').upper()
MAX_DOF = float(os.environ.get('C8_MAX_DOF', '7.0e6'))
FORCE = np.array([4000.0, 0.0, -4000.0])
OFFSET = 10000000                     # lattice node/element labels start here (skin labels are < 1e7)
K = 2 * math.pi / CELL
OUT = os.path.join(ROOT, T + TAG)
if not os.path.exists(OUT):
    os.makedirs(OUT)


def tpms(x, y, z):
    sx, cx, sy, cy, sz, cz = np.sin(x), np.cos(x), np.sin(y), np.cos(y), np.sin(z), np.cos(z)
    if T == 'gyroid':
        return sx * cy + sy * cz + sz * cx
    if T == 'diamond':
        return sx * sy * sz + sx * cy * cz + cx * sy * cz + cx * cy * sz
    if T == 'schwarzp':
        return cx + cy + cz
    if T == 'iwp':
        return 2 * (cx * cy + cy * cz + cz * cx) - (np.cos(2 * x) + np.cos(2 * y) + np.cos(2 * z))
    raise ValueError(T)


# sheet threshold for the target density and the analytic wall thickness (2 t / |grad f| at the mid-surface)
S = np.random.RandomState(0).uniform(0, 2 * math.pi, (3, 400000))
v = tpms(S[0], S[1], S[2])
TH = float(np.percentile(np.abs(v), 100.0 * RHO))
e = 1e-5
grad = np.sqrt(sum(((tpms(*(S + e * np.eye(3)[i][:, None])) - v) / e) ** 2 for i in range(3))) * K
wall = 2 * TH / float(np.median(grad[np.abs(v) < 0.1 * TH]))
print('%s rho %.2f cell %.1f mm: threshold %.4f, wall ~%.3f mm = %.2f voxels at h %.3f' % (T, RHO, CELL, TH, wall, wall / H, H))
assert wall / H >= MIN_WALL_VOX, 'walls %.2f voxels thick (< %.1f) - refine h or enlarge the cell' % (wall / H, MIN_WALL_VOX)

# voxel grid over the CAD cavity; inside test per cavity tet (barycentric)
ctet = np.load(os.path.join(SKIN, 'core_tets.npy'))
lo = ctet.reshape(-1, 3).min(0) - H
ny_half = int(math.ceil((max(abs(ctet[..., 1].min()), ctet[..., 1].max()) + H) / H))
lo[1] = 0.0 if HALF else -ny_half * H         # y = 0 is a voxel node plane; the full grid is symmetric about it
n = np.ceil((ctet.reshape(-1, 3).max(0) + H - lo) / H).astype(int)
n[1] = ny_half if HALF else 2 * ny_half
inside = np.zeros(n, dtype=bool)
for t in ctet:
    a = np.clip(np.floor((t.min(0) - lo) / H - 0.5).astype(int), 0, n)
    b = np.clip(np.ceil((t.max(0) - lo) / H - 0.5).astype(int) + 1, 0, n)
    if (b <= a).any():
        continue
    Tm = np.array([t[1] - t[0], t[2] - t[0], t[3] - t[0]]).T
    if abs(np.linalg.det(Tm)) < 1e-12:
        continue
    g = np.stack(np.meshgrid(*[lo[d] + (np.arange(a[d], b[d]) + 0.5) * H for d in range(3)], indexing='ij'), -1)
    q = (g - t[0]).dot(np.linalg.inv(Tm).T)
    inside[a[0]:b[0], a[1]:b[1], a[2]:b[2]] |= (q >= -1e-9).all(-1) & (q.sum(-1) <= 1 + 1e-9)
ii = np.nonzero(inside)
xc = [lo[d] + (ii[d] + 0.5) * H for d in range(3)]
solid = np.zeros(n, dtype=bool)
fv = np.abs(tpms(K * xc[0], K * xc[1], K * xc[2]))
TH_CAV = float(np.percentile(fv, 100.0 * RHO))   # calibrate on the cavity's own voxels (finite part, few cells)
print('threshold: unit-cell %.4f, cavity-calibrated %.4f' % (TH, TH_CAV))
solid[ii] = fv < TH_CAV
cav_vol = inside.sum() * H ** 3
rho_vox = solid.sum() / float(inside.sum())
CAV_REF = 28000.0 if HALF else 56000.0
print('cavity voxels %d (%.0f mm3, CAD %.0f), solid %d, rho %.4f' % (inside.sum(), cav_vol, CAV_REF, solid.sum(), rho_vox))
assert abs(cav_vol - CAV_REF) / CAV_REF < 0.03, 'cavity voxel volume off by >3%'
assert abs(rho_vox - RHO) / RHO < 0.02, 'voxel density %.4f off target %.2f by >2%%' % (rho_vox, RHO)

lab, ncomp = ndimage.label(solid)                   # face-connected (6-neighbour) clusters
sizes = np.bincount(lab.ravel())
sizes[0] = 0
keep = lab == sizes.argmax()
removed = int(solid.sum() - keep.sum())
print('components %d, kept %d voxels, islands removed %d' % (ncomp, keep.sum(), removed))
# shortcut: islands that touch the skin would be held by the tie; dropping all islands is conservative (< ~1 % mass)
assert removed < 0.02 * solid.sum(), 'too many disconnected voxels: %d' % removed

# lattice nodes (voxel corners), vectorised numbering
used = np.zeros(n + 1, dtype=bool)
vi = np.nonzero(keep)
for dx in (0, 1):
    for dy in (0, 1):
        for dz in (0, 1):
            used[vi[0] + dx, vi[1] + dy, vi[2] + dz] = True
nid = np.zeros(n + 1, dtype=np.int64)
nid[used] = np.arange(1, used.sum() + 1) + OFFSET
nn = int(used.sum())
ne = int(keep.sum())

# skin data from the frozen inp: node coords, free-face nodes, BC node counts
lines = open(os.path.join(SKIN, 'skin_mesh.inp')).read().split('\n')
sec, skin_xyz, conn, free, nsets = None, {}, {}, [], {}
for L in lines:
    if not L or L.startswith('**'):
        continue
    if L.startswith('*'):
        k = L.lower()
        sec = 'node' if k.startswith('*node') else 'elem' if k.startswith('*element') else \
            'surf' if k.startswith('*surface') else ('nset', L.split('=')[1].strip()) if k.startswith('*nset') else None
        if isinstance(sec, tuple):
            nsets[sec[1]] = []
        continue
    p = L.split(',')
    if sec == 'node':
        skin_xyz[int(p[0])] = [float(c) for c in p[1:4]]
    elif sec == 'elem':
        conn[int(p[0])] = [int(c) for c in p[1:]]
    elif sec == 'surf':
        free.append((int(p[0]), int(p[1].strip()[1:])))
    elif isinstance(sec, tuple):
        nsets[sec[1]] += [int(c) for c in p if c.strip()]
FACE6 = {1: (0, 1, 2, 4, 5, 6), 2: (0, 3, 1, 7, 8, 4), 3: (1, 3, 2, 8, 9, 5), 4: (2, 3, 0, 9, 7, 6)}
surf_nodes = sorted(set(conn[el][i] for el, s in free for i in FACE6[s]))
sp = np.array([skin_xyz[k] for k in surf_nodes])
# slave = lattice nodes within ~TIE_TOL of a skin surface node (Abaqus ties only those within the tolerance)
near = np.zeros(n + 1, dtype=bool)
gi = np.round((sp - lo) / H).astype(int)
ok = ((gi >= 0) & (gi <= n)).all(1)
near[gi[ok, 0], gi[ok, 1], gi[ok, 2]] = True
r = int(math.ceil(TIE_TOL / H))
near = ndimage.binary_dilation(near, structure=np.ones((2 * r + 1,) * 3, dtype=bool))
slave = nid[near & used]
lat_sym = nid[:, 0, :][used[:, 0, :]] if HALF else np.zeros(0, dtype=np.int64)   # lattice nodes on y = 0
skin_nodes = len(skin_xyz)
dof = 3 * (skin_nodes + nn)
print('lattice: %d C3D8, %d nodes; skin: %d C3D10, %d nodes; tie slaves %d; total DOF %.2fM' % (
    ne, nn, len(conn), skin_nodes, len(slave), dof / 1e6))
assert dof <= MAX_DOF, 'model has %.2fM DOF (limit %.2fM)' % (dof / 1e6, MAX_DOF / 1e6)

# half-cut preview (y = 0 plane) for the user check before solving
j0 = int(round((0.0 - lo[1]) / H))
np.savez_compressed(os.path.join(OUT, 'c8_%s_halfcut.npz' % T), solid=keep[:, j0, :], inside=inside[:, j0, :],
                    x0=lo[0], z0=lo[2], h=H)
stats = dict(type=T, rho_target=RHO, rho_voxel=round(float(rho_vox), 4), cell_mm=CELL, h_mm=H,
             wall_mm=round(wall, 3), wall_voxels=round(wall / H, 2), cavity_vol_mm3=round(float(cav_vol), 1),
             lattice_vol_mm3=round(ne * H ** 3, 1), lattice_elems=ne, lattice_nodes=nn, islands_removed=removed,
             skin_elems=len(conn), skin_nodes=skin_nodes, tie_slaves=int(len(slave)), dof=dof, solver=SOLVER,
             tie_tol_mm=TIE_TOL, half_model=HALF, tag=TAG, skin_mesh=os.path.basename(SKIN))
json.dump(stats, open(os.path.join(OUT, 'c8_%s_stats.json' % T), 'w'), indent=2)
if os.environ.get('C8_CHECK_ONLY'):
    print(json.dumps(stats, indent=2))
    sys.exit(0)


def rows(ids):
    return [', '.join(str(int(v)) for v in ids[a:a + 16]) for a in range(0, len(ids), 16)]


ring = nsets['RING_NODES']
f_node = (0.5 if HALF else 1.0) * FORCE / len(ring)   # half model carries half the load
f = open(os.path.join(OUT, 'c8_%s.inp' % T), 'w')
# two parts (SKIN, LATTICE) in one assembly, so CAE / Viewer can show the whole part or LATTICE-1 alone
f.write('*Heading\nCycle 8 real-geometry %s lattice rho %.2f cell %.1f mm h %.3f mm, tied to frozen skin\n' % (T, RHO, CELL, H))
f.write('*Part, name=SKIN\n')
f.write(open(os.path.join(SKIN, 'skin_mesh.inp')).read())   # frozen skin mesh, copied unchanged
f.write('*Solid Section, elset=SKIN, material=TI64\n,\n*End Part\n*Part, name=LATTICE\n*Node\n')
un = np.nonzero(used)
for a, b, c, k in zip(un[0], un[1], un[2], nid[un]):
    f.write('%d, %.5f, %.5f, %.5f\n' % (k, lo[0] + a * H, lo[1] + b * H, lo[2] + c * H))
f.write('*Element, type=C3D8, elset=LATTICE\n')
for m_, (a, b, c) in enumerate(zip(*vi)):
    q = (nid[a, b, c], nid[a + 1, b, c], nid[a + 1, b + 1, c], nid[a, b + 1, c],
         nid[a, b, c + 1], nid[a + 1, b, c + 1], nid[a + 1, b + 1, c + 1], nid[a, b + 1, c + 1])
    f.write('%d, %s\n' % (OFFSET + m_ + 1, ', '.join(str(int(x)) for x in q)))
sym_bc = ['SKIN-1.SYM_NODES, 2, 2', 'LATTICE-1.LAT_SYM, 2, 2'] if HALF else []
f.write('\n'.join(['*Nset, nset=LAT_TIE'] + rows(np.sort(slave)) +
                  (['*Nset, nset=LAT_SYM'] + rows(np.sort(lat_sym)) if HALF else []) + [
    '*Surface, type=NODE, name=LAT_SLAVE', 'LAT_TIE, 1.',
    '*Solid Section, elset=LATTICE, material=TI64', ',', '*End Part',
    '*Assembly, name=Assembly',
    '*Instance, name=SKIN-1, part=SKIN', '*End Instance',
    '*Instance, name=LATTICE-1, part=LATTICE', '*End Instance',
    '*Tie, name=SKIN_LATTICE, adjust=NO, position tolerance=%.3f' % TIE_TOL, 'LATTICE-1.LAT_SLAVE, SKIN-1.SKIN_FREE',
    '*End Assembly',
    '*Material, name=TI64', '*Elastic', '113763., 0.35', '*Density', '4.43e-09',
    '*Boundary', 'SKIN-1.BOLT_NODES, ENCASTRE'] + sym_bc + [
    '*Step, name=Load, nlgeom=NO%s' % (', solver=ITERATIVE' if SOLVER == 'ITERATIVE' else ''), '*Static',
    '*Cload', 'SKIN-1.RING_NODES, 1, %.6e' % f_node[0], 'SKIN-1.RING_NODES, 3, %.6e' % f_node[2],
    '*Output, field', '*Node Output', 'U', '*Element Output', 'S',
    '*End Step']) + '\n')
f.close()
print('written', os.path.join(OUT, 'c8_%s.inp' % T))
print(json.dumps(stats, indent=2))
