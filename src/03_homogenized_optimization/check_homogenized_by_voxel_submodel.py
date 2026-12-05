# Cycle 5: explicit voxel SUBMODEL of the arm-root hot zone, driven by the cycle-4 global (homogenised) ODB.
# Every voxel centre is located in the global tet mesh; skin / Ti64-thickened elements -> solid, lattice elements ->
# solid only where |f_TPMS| < t(type, rho) (the real sheet walls). All solid voxels are Ti-6Al-4V C3D8. The cut faces of
# the box are driven by the global displacements (*Submodel). Output: <out>.inp (+ stats json).
# Run (Abaqus python, numpy):  abaqus python check_homogenized_by_voxel_submodel.py [out_name]
# Then: abaqus job=<out_name> globalmodel=<global odb> cpus=4 interactive
from __future__ import print_function
import json, math, os, sys, collections
import numpy as np
from odbAccess import openOdb

HERE = os.path.dirname(os.path.abspath(__file__))
GLOBAL_RUN = os.environ.get('SUB_GLOBAL', os.path.join(HERE, 'bracket_opt_cycle4_new'))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'cycle5_sub'
BOX = dict(x=(103.0, 119.0), y=(-5.0, 5.0), z=(44.0, 66.0))   # around the 2 remaining hot elements (x~115, z 52-57)
H = float(os.environ.get('SUB_H', '0.15'))                     # voxel size (mm); I-WP/gyroid 0.25 walls ~0.3-0.4 mm
L = 4.0
K = 2 * math.pi / L
MAX_ELEMS = int(os.environ.get('SUB_MAX_ELEMS', '1500000'))
ZONE = {'GYR': 'gyroid', 'DIA': 'diamond', 'SWP': 'schwarzp', 'IWP': 'iwp'}


def tpms(t, x, y, z):
    sx, cx, sy, cy, sz, cz = np.sin(x), np.cos(x), np.sin(y), np.cos(y), np.sin(z), np.cos(z)
    if t == 'gyroid':
        return sx * cy + sy * cz + sz * cx
    if t == 'diamond':
        return sx * sy * sz + sx * cy * cz + cx * sy * cz + cx * cy * sz
    if t == 'schwarzp':
        return cx + cy + cz
    if t == 'iwp':
        return 2 * (cx * cy + cy * cz + cz * cx) - (np.cos(2 * x) + np.cos(2 * y) + np.cos(2 * z))
    raise ValueError(t)


_rng = np.random.RandomState(0)
_S = _rng.uniform(0, 2 * math.pi, (3, 80000))
_tc = {}


def thresh(t, rho):
    if (t, rho) not in _tc:
        _tc[(t, rho)] = float(np.percentile(np.abs(tpms(t, _S[0], _S[1], _S[2])), 100.0 * rho))
    return _tc[(t, rho)]


hist = json.load(open(os.path.join(GLOBAL_RUN, 'opt_history.json')))
job = str(hist[-1]['job'])
odb_path = os.path.join(GLOBAL_RUN, job + '.odb')
Z = json.load(open(os.path.join(GLOBAL_RUN, job + '_zones.json')))
zone_of = dict(zip(Z['labels'], [str(z) for z in Z['zones']]))
o = openOdb(odb_path, readOnly=True)
inst = [i for i in o.rootAssembly.instances.values() if 'CORE_E' in i.elementSets.keys()][0]
coord = dict((n.label, n.coordinates) for n in inst.nodes)

nx, ny, nz = [int(round((BOX[a][1] - BOX[a][0]) / H)) for a in 'xyz']
lab = np.zeros((nx, ny, nz), dtype=np.int64)            # global element label containing each voxel centre (0 = outside)
xc = BOX['x'][0] + (np.arange(nx) + 0.5) * H
yc = BOX['y'][0] + (np.arange(ny) + 0.5) * H
zc = BOX['z'][0] + (np.arange(nz) + 0.5) * H
n_tets = 0
box_tets = []   # (corner coords 4x3, corner labels) of global tets touching the box
for e in inst.elements:
    p = np.array([coord[c] for c in e.connectivity[:4]])
    lo, hi = p.min(0), p.max(0)
    if hi[0] < BOX['x'][0] or lo[0] > BOX['x'][1] or hi[1] < BOX['y'][0] or lo[1] > BOX['y'][1] or hi[2] < BOX['z'][0] or lo[2] > BOX['z'][1]:
        continue
    n_tets += 1
    box_tets.append((p, e.connectivity[:4]))
    i0, i1 = [int(v) for v in np.clip([math.floor((lo[0] - BOX['x'][0]) / H), math.ceil((hi[0] - BOX['x'][0]) / H)], 0, nx)]
    j0, j1 = [int(v) for v in np.clip([math.floor((lo[1] - BOX['y'][0]) / H), math.ceil((hi[1] - BOX['y'][0]) / H)], 0, ny)]
    k0, k1 = [int(v) for v in np.clip([math.floor((lo[2] - BOX['z'][0]) / H), math.ceil((hi[2] - BOX['z'][0]) / H)], 0, nz)]
    if i1 <= i0 or j1 <= j0 or k1 <= k0:
        continue
    X, Y, Zz = np.meshgrid(xc[i0:i1], yc[j0:j1], zc[k0:k1], indexing='ij')
    T = np.array([p[1] - p[0], p[2] - p[0], p[3] - p[0]]).T
    try:
        Ti = np.linalg.inv(T)
    except np.linalg.LinAlgError:
        continue
    q = np.stack([X - p[0][0], Y - p[0][1], Zz - p[0][2]], -1).dot(Ti.T)
    inside = (q >= -1e-9).all(-1) & (q.sum(-1) <= 1 + 1e-9)
    sub = lab[i0:i1, j0:j1, k0:k1]
    sub[inside & (sub == 0)] = e.label
print('tets in box: %d, voxels %d x %d x %d = %d, inside bracket %d' % (n_tets, nx, ny, nz, lab.size, int((lab > 0).sum())))

# solid mask: skin / Ti64 -> solid; lattice zones -> TPMS sheet walls
X, Y, Zz = np.meshgrid(xc, yc, zc, indexing='ij')
solid = np.zeros(lab.shape, dtype=bool)
kind = np.zeros(lab.shape, dtype=np.int8)               # 1 = skin/solid Ti64, 2 = lattice wall
labels_in = np.unique(lab[lab > 0])
for L_ in labels_in:
    m = lab == L_
    zname = zone_of.get(int(L_))
    if zname is None or zname == 'TI64':                # not a core element -> skin
        solid |= m
        kind[m] = 1
        continue
    t = ZONE[zname[:3]]
    rho = int(zname[4:]) / 100.0
    w = m & (np.abs(tpms(t, K * X, K * Y, K * Zz)) < thresh(t, rho))
    solid |= w
    kind[w] = 2

# keep the largest face-connected solid cluster (floating wall fragments would make K singular)
idx = np.flatnonzero(solid.ravel())
comp = -np.ones(solid.size, dtype=np.int64)
S = solid.ravel()
best, best_n, cid = -1, 0, 0
strides = (ny * nz, nz, 1)
for s in idx:
    if comp[s] >= 0:
        continue
    dq = collections.deque([s]); comp[s] = cid; n = 0
    while dq:
        v = dq.popleft(); n += 1
        i, r = divmod(v, ny * nz); j, k = divmod(r, nz)
        for a, b, c in ((i + 1, j, k), (i - 1, j, k), (i, j + 1, k), (i, j - 1, k), (i, j, k + 1), (i, j, k - 1)):
            if 0 <= a < nx and 0 <= b < ny and 0 <= c < nz:
                u = a * strides[0] + b * strides[1] + c
                if S[u] and comp[u] < 0:
                    comp[u] = cid; dq.append(u)
    if n > best_n:
        best, best_n = cid, n
    cid += 1
keep = (comp == best).reshape(solid.shape)
removed = int(solid.sum() - keep.sum())
ne = int(keep.sum())
print('solid voxels %d (skin %d, lattice %d); islands removed %d; components %d' % (
    ne, int((keep & (kind == 1)).sum()), int((keep & (kind == 2)).sum()), removed, cid))
assert 0 < ne <= MAX_ELEMS, 'submodel has %d elements (limit %d)' % (ne, MAX_ELEMS)

# nodes / C3D8 elements; driven nodes = nodes on the 6 box faces that belong to solid voxels
nid = {}
nodes = []
def node(i, j, k):
    key = (i, j, k)
    if key not in nid:
        nodes.append((BOX['x'][0] + i * H, BOX['y'][0] + j * H, BOX['z'][0] + k * H))
        nid[key] = len(nodes)
    return nid[key]
els, eskin, elat = [], [], []
for (i, j, k) in zip(*np.nonzero(keep)):
    i, j, k = int(i), int(j), int(k)
    els.append((node(i, j, k), node(i + 1, j, k), node(i + 1, j + 1, k), node(i, j + 1, k),
                node(i, j, k + 1), node(i + 1, j, k + 1), node(i + 1, j + 1, k + 1), node(i, j + 1, k + 1)))
    (eskin if kind[i, j, k] == 1 else elat).append(len(els))
driven = sorted(v for (i, j, k), v in nid.items() if i in (0, nx) or j in (0, ny) or k in (0, nz))
# Drive the cut faces: interpolate the global displacement (linear on the 4 tet corners) at every driven node.
# (Abaqus *Submodel could not map a part-less voxel mesh onto the instance-based global ODB.)
U = dict((v.nodeLabel, v.data) for v in o.steps.values()[-1].frames[-1].fieldOutputs['U'].getSubset(region=inst).values)
G = 2.0
grid = {}
for t, (p, conn) in enumerate(box_tets):
    lo, hi = p.min(0), p.max(0)
    for a in range(int(math.floor(lo[0] / G)), int(math.floor(hi[0] / G)) + 1):
        for b in range(int(math.floor(lo[1] / G)), int(math.floor(hi[1] / G)) + 1):
            for c in range(int(math.floor(lo[2] / G)), int(math.floor(hi[2] / G)) + 1):
                grid.setdefault((a, b, c), []).append(t)
bc_lines, n_far = [], 0
for v in driven:
    x = np.array(nodes[v - 1])
    best = None
    for t in grid.get(tuple(int(math.floor(x[i] / G)) for i in range(3)), ()):
        p, conn = box_tets[t]
        T = np.array([p[1] - p[0], p[2] - p[0], p[3] - p[0]]).T
        try:
            q = np.linalg.solve(T, x - p[0])
        except np.linalg.LinAlgError:
            continue
        lam = np.array([1 - q.sum(), q[0], q[1], q[2]])
        out = -lam.min()                       # 0 inside; >0 = distance-like outside measure
        if best is None or out < best[0]:
            best = (out, lam, conn)
        if out <= 1e-9:
            break
    assert best is not None, 'no global tet near driven node %d at %s' % (v, x)
    out, lam, conn = best
    if out > 1e-6:
        n_far += 1                             # node just outside the global mesh (voxel corner): extrapolate from nearest tet
    u = sum(lam[i] * np.array(U[conn[i]]) for i in range(4))
    for d in range(3):
        bc_lines.append('%d, %d, %d, %.6e' % (v, d + 1, d + 1, u[d]))
print('driven nodes %d, outside global mesh (extrapolated) %d' % (len(driven), n_far))

w = ['*Heading', 'Cycle-5 voxel submodel of arm root, box %s, h=%.3f mm, global %s' % (BOX, H, odb_path), '*Node']
w += ['%d, %.5f, %.5f, %.5f' % ((n + 1,) + p) for n, p in enumerate(nodes)]
w.append('*Element, type=C3D8, elset=ALLV')
w += ['%d, %s' % (n + 1, ', '.join(str(c) for c in e)) for n, e in enumerate(els)]
for name, ids in (('SKIN_V', eskin), ('LATTICE_V', elat)):
    w.append('*Elset, elset=%s' % name)
    w += [', '.join(str(v) for v in ids[a:a + 16]) for a in range(0, len(ids), 16)]
w.append('*Nset, nset=DRIVEN')
w += [', '.join(str(v) for v in driven[a:a + 16]) for a in range(0, len(driven), 16)]
w += ['*Material, name=TI64', '*Elastic', '113763., 0.35', '*Density', '4.43e-09',
      '*Solid Section, elset=ALLV, material=TI64', ',',
      '*Step, name=SUB, nlgeom=NO', '*Static', '1., 1., 1e-05, 1.',
      '*Boundary'] + bc_lines + [
      '*Output, field', '*Node Output', 'U', '*Element Output', 'S', '*End Step']
open(OUT + '.inp', 'w').write('\n'.join(w) + '\n')
stats = dict(box=BOX, h=H, voxels=int(lab.size), solid=ne, skin=len(eskin), lattice=len(elat), nodes=len(nodes),
             driven=len(driven), islands_removed=removed, global_odb=odb_path, global_job=job,
             zones_in_box=sorted(set(zone_of.get(int(l), 'SKIN') for l in labels_in)))
json.dump(stats, open(OUT + '_stats.json', 'w'), indent=2)
print(json.dumps(stats, indent=2))
o.close()
