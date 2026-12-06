# -*- coding: utf-8 -*-
"""P1 Repaired Symmetric Skin Mesh (skin_v2):
Fixes the root causes found in skin_mesh_clean:
  1. Tightens chordal deviationFactor (0.05 -> 0.015) and minSizeFactor (0.08 -> 0.12)
     to stop mid-edge overshoot on small-radius fillets (root cause of all 10 neg-vertex-J elems).
  2. Adds local edge refinement (<= 0.55 mm) on non-hole small-radius arcs (R <= 6.8 mm)
     and around the inner pocket corner (x 102-107, z 24-31 -> SKIN-1.47526 region) & x 53-59.
  3. Checks 18-point C3D10 Jacobian on the y >= 0 half-mesh BEFORE mirroring; logs whether any
     non-BC mid-node needs relaxation (0 target if CAE refinement alone resolves all 18 pts).
  4. Exports clean mirror-symmetric skin_mesh.inp, core_tets.npy, skin_stats.json, skin_geometry.cae.

Run: C:\SIMULIA\Commands\abaqus.bat cae noGUI=build_skin_mesh_v2.py
"""
from abaqus import *
from abaqusConstants import *
from caeModules import *
import json
import math
import os
import mesh
import numpy as np

OUT = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond_verification_20261202\p1_skin_mesh\skin_v2'
STEP = r'C:\Users\ASUS\Desktop\Bracket_A_TopOpt_Ti64\03_abaqus\fusion_match\bracket_shell_and_core.step'

HOLE_N = 32
HOLE_MAX = 0.6
SEED = 1.4
DEV = 0.015
MIN_SIZE = 0.12
DEFILLET_R = 0.30
BOX_HALF = 6.0
VT_EDGE = 0.35
SLIVER_AR = 4.0
FULL = True

VOL = dict(SHELL=47651.0, CORE=56000.0)
BOLTS = [(9.5, 9.5), (9.5, -9.5), (47.5, 9.5), (47.5, -9.5)]
R_BOLT, Z_BOLT, R_BORE = 2.6, (14.0, 17.0), 4.75
LOAD = dict(x=111.0, z=14.0, r=8.0)

if not os.path.exists(OUT):
    os.makedirs(OUT)
assert not os.path.exists(os.path.join(OUT, 'skin_mesh.inp')), 'Refusing to overwrite existing skin_v2!'
os.chdir(OUT)

m = mdb.models['Model-1']
g = m.openStep(STEP, scaleFromFile=OFF) if hasattr(m, 'openStep') else mdb.openStep(STEP, scaleFromFile=OFF)
parts = [
    m.PartFromGeometryFile(
        name=str('B%d' % i), geometryFile=g, bodyNum=i + 1, scale=10.0,
        combine=False, dimensionality=THREE_D, type=DEFORMABLE_BODY,
    )
    for i in range(2)
]
bbs = [p.cells.getBoundingBox() for p in parts]
spans = [bb['high'][0] - bb['low'][0] for bb in bbs]
br, core_geo = (parts[0], parts[1]) if spans[0] > spans[1] else (parts[1], parts[0])
cv = [br.getVolume(cells=br.cells[k:k + 1]) for k in range(len(br.cells))]
assert len(cv) == 2 and abs(min(cv) - VOL['CORE']) / VOL['CORE'] < 0.02, 'unexpected cells %s' % cv
k_cav = cv.index(min(cv))
br.RemoveCells(cellList=br.cells[k_cav:k_cav + 1])
keep = set(br.cells[0].getFaces())
stray = [br.faces[i] for i in range(len(br.faces)) if i not in keep]
if stray:
    br.RemoveFaces(faceList=stray, deleteCells=False)

_a = m.rootAssembly
_iF = _a.Instance(name='FILLED', part=br, dependent=ON)
_iC = _a.Instance(name='CAVITY', part=core_geo, dependent=ON)
_a.InstanceFromBooleanCut(name='SKIN', instanceToBeCut=_iF, cuttingInstances=(_iC,), originalInstances=SUPPRESS)
br = m.parts['SKIN']
assert len(br.cells) == 1 and abs(br.getVolume() - VOL['SHELL']) / VOL['SHELL'] < 0.002
print('v2 skin solid by Boolean cut: %.2f mm3' % br.getVolume())

# Enhanced de-filleting for all faces containing R <= 0.30 mm arc (protects holes)
ign = []
ign_seen = set()
n_defillet = 0
for f in br.faces:
    rr = set()
    long_edges = []
    for ei in f.getEdges():
        e = br.edges[ei]
        elen = float(e.getSize(printResults=False))
        is_protected = False
        try:
            er = round(float(e.getRadius()), 3)
            rr.add(er)
            for prot in (2.6, 4.75, 8.0):
                if abs(er - prot) < 0.05:
                    is_protected = True
        except Exception:
            pass
        if not is_protected and elen > 0.60:
            long_edges.append(e)
    if rr and any(r <= DEFILLET_R for r in rr):
        n_defillet += 1
        for e in long_edges:
            if int(e.index) not in ign_seen:
                ign_seen.add(int(e.index))
                ign.append(e)
if ign:
    br.ignoreEntity(entities=tuple(ign))
print('v2 de-fillet: %d faces, %d edges ignored' % (n_defillet, len(ign)))

dp = br.DatumPlaneByPrincipalPlane(principalPlane=XZPLANE, offset=0.0)
br.PartitionCellByDatumPlane(datumPlane=br.datums[dp.id], cells=br.cells)
assert len(br.cells) == 2

N_PART = 0
_xs = sorted(set(bx for bx, _ in BOLTS))
_ys = sorted(set(abs(by) for _, by in BOLTS))
ALL_PLANES = {
    'x': tuple((YZPLANE, x + s) for x in _xs for s in (-BOX_HALF, BOX_HALF)),
    'y': tuple((XZPLANE, sg * (y + s)) for y in _ys for s in (-BOX_HALF, BOX_HALF) for sg in (-1, 1)),
    'z': ((XYPLANE, 20.0),),
}
for plane, off in [pl for k in 'xyz' for pl in ALL_PLANES[k]]:
    d = br.DatumPlaneByPrincipalPlane(principalPlane=plane, offset=off)
    try:
        br.PartitionCellByDatumPlane(datumPlane=br.datums[d.id], cells=br.cells)
        N_PART += 1
    except Exception as ex:
        print('partition skipped:', ex)

# Virtual topology: merge ultra-short/sliver edges cleanly without coarse merging of transitions
br.createVirtualTopology(
    mergeShortEdges=True, shortEdgeThreshold=VT_EDGE,
    mergeSmallFaces=True, smallFaceAreaThreshold=VT_EDGE ** 2 * 2,
    mergeSliverFaces=True, faceAspectRatioThreshold=SLIVER_AR,
    mergeSmallAngleFaces=False, mergeThinStairFaces=False,
    ignoreRedundantEntities=True, cornerAngleTolerance=30.0, applyBlendControls=False,
)
half = [c for c in br.cells if c.pointOn[0][1] > 0]
assert len(half) * 2 == len(br.cells)

br.seedPart(size=SEED, deviationFactor=DEV, minSizeFactor=MIN_SIZE)

# Local edge seeding:
# 1) Fine 32-segment circular seeding on bolt holes (R2.6, R4.75) and bearing bore (R8.0)
# 2) Tight curved seeding (<= 0.55 mm) on non-hole curved edges with R <= 7.0 mm and inner pocket regions
HOLE_R = (2.6, 4.75, 8.0)
n_hole = {}
n_local_curved = 0
for e in br.edges:
    rad = None
    try:
        rad = float(e.getRadius())
    except Exception:
        pass
    if rad is not None:
        matched_hole = False
        for R in HOLE_R:
            if abs(rad - R) < 0.01:
                br.seedEdgeBySize(
                    edges=(e,), size=min(HOLE_MAX, 2.0 * math.pi * R / HOLE_N),
                    deviationFactor=0.01, constraint=FINER,
                )
                n_hole[R] = n_hole.get(R, 0) + 1
                matched_hole = True
        if not matched_hole and rad <= 7.0:
            br.seedEdgeBySize(
                edges=(e,), size=min(0.55, max(0.30, rad / 6.0)),
                deviationFactor=0.01, constraint=FINER,
            )
            n_local_curved += 1
    else:
        # Target inner pocket transition (x 102..107, z 24..31 -> 47526 area) & base end (x 53..59, z 12..18 -> 63869)
        try:
            pt = e.pointOn[0]
            if (101.5 <= pt[0] <= 107.0 and 24.0 <= pt[2] <= 31.0) or (53.0 <= pt[0] <= 59.0 and 12.0 <= pt[2] <= 18.0):
                br.seedEdgeBySize(edges=(e,), size=0.65, deviationFactor=0.01, constraint=FINER)
                n_local_curved += 1
        except Exception:
            pass
print('v2 hole seeds:', n_hole, '| local curved/pocket refined edges:', n_local_curved)

br.setMeshControls(regions=br.cells, elemShape=TET, technique=FREE, allowMapped=False)
br.setElementType(regions=(br.cells,), elemTypes=(mesh.ElemType(elemCode=C3D10, elemLibrary=STANDARD),))
br.generateMesh(regions=half)

QUAL = {}
for crit, thr in ((SHAPE_FACTOR, 0.01), (SMALL_ANGLE, 10.0), (LARGE_ANGLE, 160.0)):
    r = br.verifyMeshQuality(criterion=crit, threshold=thr)
    QUAL[str(crit)] = set(e.label for e in r['failedElements'])
print('v2 mesh quality (half):', dict((k, len(v)) for k, v in QUAL.items()))

core_geo.seedPart(size=1.6, deviationFactor=0.05, minSizeFactor=0.08)
core_geo.setMeshControls(regions=core_geo.cells, elemShape=TET, technique=FREE)
core_geo.setElementType(regions=(core_geo.cells,), elemTypes=(mesh.ElemType(elemCode=C3D4, elemLibrary=STANDARD),))
core_geo.generateMesh()
ctet = np.array([[n.coordinates for n in e.getNodes()[:4]] for e in core_geo.elements])
np.save('core_tets.npy', ctet)

ncoord = dict((n.label, np.array(n.coordinates, dtype=np.float64)) for n in br.nodes)
elems = [(e.label, [n.label for n in e.getNodes()]) for e in br.elements]
for k, c in ncoord.items():
    if abs(c[1]) < 1e-5:
        c[1] = 0.0

# 18-point Jacobian audit on y >= 0 half BEFORE mirroring
PAIRS = ((0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3))
DL = np.vstack((-np.ones(3), np.eye(3)))
A_GP = (5.0 - math.sqrt(5.0)) / 20.0
B_GP = (5.0 + 3.0 * math.sqrt(5.0)) / 20.0
PTS18 = [
    (B_GP, A_GP, A_GP, A_GP), (A_GP, B_GP, A_GP, A_GP), (A_GP, A_GP, B_GP, A_GP), (A_GP, A_GP, A_GP, B_GP),
    (1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 1.0, 0.0), (0.0, 0.0, 0.0, 1.0),
    (0.5, 0.5, 0.0, 0.0), (0.0, 0.5, 0.5, 0.0), (0.5, 0.0, 0.5, 0.0),
    (0.5, 0.0, 0.0, 0.5), (0.0, 0.5, 0.0, 0.5), (0.0, 0.0, 0.5, 0.5),
    (1.0/3.0, 1.0/3.0, 1.0/3.0, 0.0), (1.0/3.0, 1.0/3.0, 0.0, 1.0/3.0),
    (0.0, 1.0/3.0, 1.0/3.0, 1.0/3.0), (1.0/3.0, 0.0, 1.0/3.0, 1.0/3.0),
]


def min_det18_of_elem(conn):
    x = np.array([ncoord[nid] for nid in conn], dtype=np.float64)
    md = 1e99
    for L in PTS18:
        L = np.asarray(L)
        d = np.vstack(((4.0 * L[:, None] - 1.0) * DL, np.array([4.0 * (L[i]*DL[j] + L[j]*DL[i]) for i, j in PAIRS])))
        det = float(np.linalg.det(np.dot(x.T, d)))
        if det < md:
            md = det
    return md


# Identify protected BC nodes (BOLT + RING) so they are NEVER moved if relaxation is needed
protected_bc = set()
for nid, (x, y, z) in ncoord.items():
    for hx, hy in BOLTS:
        r = math.hypot(x - hx, y - hy)
        if (Z_BOLT[0] - 0.20 <= z <= Z_BOLT[1] + 0.20 and r <= R_BOLT + 0.20) or \
                (z > Z_BOLT[1] + 0.20 and R_BORE - 0.20 <= r <= R_BORE + 0.20):
            protected_bc.add(nid)
            break
    if abs(y) <= 4.5 and math.hypot(x - LOAD['x'], z - LOAD['z']) <= LOAD['r'] + 0.20:
        protected_bc.add(nid)

# Vectorized 18-point Jacobian scan over half mesh (< 0.5 s)
max_nid_h = max(ncoord.keys())
xyz_h_arr = np.zeros((max_nid_h + 1, 3), dtype=np.float64)
for _nid, _c in ncoord.items():
    xyz_h_arr[_nid] = _c
conn_h_arr = np.array([c for _, c in elems], dtype=np.int64)
el_xyz_h = xyz_h_arr[conn_h_arr]  # (NH, 10, 3)
min_d_arr = np.full(len(elems), 1e99, dtype=np.float64)
for _L in PTS18:
    _La = np.asarray(_L, dtype=np.float64)
    _dN = np.vstack(((4.0 * _La[:, None] - 1.0) * DL, np.array([4.0 * (_La[i]*DL[j] + _La[j]*DL[i]) for i, j in PAIRS])))
    _J = np.einsum('eai,aj->eji', el_xyz_h, _dN)
    _det = np.linalg.det(_J)
    min_d_arr = np.minimum(min_d_arr, _det)

bad_idx_h = np.flatnonzero(min_d_arr <= 1e-6)
cae_bad_half = [(elems[i][0], elems[i][1], float(min_d_arr[i])) for i in bad_idx_h]
print('Half-mesh 18-pt Jacobian check directly from CAE: %d elements with detJ <= 1e-6' % len(cae_bad_half))

# Build node->element adjacency to ensure relaxation never breaks an adjacent healthy element
relaxed_nodes = {}
if cae_bad_half:
    nid_to_elems = {}
    for lab, conn in elems:
        for nid in conn:
            nid_to_elems.setdefault(nid, []).append((lab, conn))
    for lab, conn, md in cae_bad_half:
        if min_det18_of_elem(conn) > 1e-5:
            continue
        # Relax non-BC mid-edge nodes of this element toward straight midpoint
        for k_mid, (a, b) in enumerate(PAIRS):
            mnid = conn[4 + k_mid]
            if mnid in protected_bc:
                continue
            mid_straight = 0.5 * (ncoord[conn[a]] + ncoord[conn[b]])
            cur_pos = ncoord[mnid].copy()
            for frac in (0.25, 0.5, 0.75, 1.0):
                cand = (1.0 - frac) * cur_pos + frac * mid_straight
                ncoord[mnid] = cand
                if all(min_det18_of_elem(c2) > 1e-5 for _, c2 in nid_to_elems[mnid]):
                    relaxed_nodes[int(mnid)] = float(frac)
                    break
            else:
                ncoord[mnid] = cur_pos

# Re-check vectorized after any relaxation
for _nid, _c in ncoord.items():
    xyz_h_arr[_nid] = _c
el_xyz_h = xyz_h_arr[conn_h_arr]
min_d_after = np.full(len(elems), 1e99, dtype=np.float64)
for _L in PTS18:
    _La = np.asarray(_L, dtype=np.float64)
    _dN = np.vstack(((4.0 * _La[:, None] - 1.0) * DL, np.array([4.0 * (_La[i]*DL[j] + _La[j]*DL[i]) for i, j in PAIRS])))
    _det = np.linalg.det(np.einsum('eai,aj->eji', el_xyz_h, _dN))
    min_d_after = np.minimum(min_d_after, _det)
remaining_bad = int(np.count_nonzero(min_d_after <= 0.0))
print('After targeted non-BC relaxation (%d mid-nodes): %d non-positive 18pt elems in half mesh' % (
    len(relaxed_nodes), remaining_bad))
assert remaining_bad == 0, 'Still have %d non-positive elements!' % remaining_bad

sym_nodes = [k for k, c in ncoord.items() if c[1] == 0.0]
NH = len(elems)
if FULL:
    NOFF, EOFF = max(ncoord), max(l for l, _ in elems)
    mir = {}
    for k, c in list(ncoord.items()):
        mir[k] = k if c[1] == 0.0 else k + NOFF
        if c[1] != 0.0:
            ncoord[k + NOFF] = np.array([c[0], -c[1], c[2]])
    PERM = (0, 2, 1, 3, 6, 5, 4, 7, 9, 8)
    elems += [(l + EOFF, [mir[conn[i]] for i in PERM]) for l, conn in elems]

P = np.array([[ncoord[c] for c in conn[:4]] for _, conn in elems])
cen = P.mean(1)
vol = np.abs(np.einsum('ij,ij->i', P[:, 1] - P[:, 0], np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 0]))) / 6.0
sv = np.einsum('ij,ij->i', P[:, 1] - P[:, 0], np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 0]))
assert ((sv[:NH] > 0) == (sv[NH:] > 0)).all(), 'mirrored tets changed orientation'

skin_vol = float(vol.sum())
skin_set = set(l for l, _ in elems)
bad = set()
for v in QUAL.values():
    bad |= v
bad_half = len(bad & skin_set)
bad_skin = bad_half * (2 if FULL else 1)

used = sorted(set(c for _, conn in elems for c in conn))
FACES = ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0))
cnt = {}
for lab, conn in elems:
    for f in FACES:
        k = tuple(sorted(conn[i] for i in f))
        cnt[k] = cnt.get(k, 0) + 1
free = [(lab, s + 1) for lab, conn in elems for s, f in enumerate(FACES) if cnt[tuple(sorted(conn[i] for i in f))] == 1]

bolt, ring = [], []
for nid in used:
    x, y, z = ncoord[nid]
    for hx, hy in BOLTS:
        r = math.hypot(x - hx, y - hy)
        if (Z_BOLT[0] - 0.15 <= z <= Z_BOLT[1] + 0.15 and r <= R_BOLT + 0.15) or \
                (z > Z_BOLT[1] + 0.15 and R_BORE - 0.15 <= r <= R_BORE + 0.15):
            bolt.append(nid)
            break
    if abs(y) <= 4.4 and math.hypot(x - LOAD['x'], z - LOAD['z']) <= LOAD['r'] + 0.15:
        ring.append(nid)

# Separate RING_SURF faces on the R8.0 bearing bore (radial distance R8.0 +- 0.12 mm from (111,0,14), |y|<=4.5)
el_dict = dict(elems)
ring_surf = []
for lab, s in free:
    f_idx = FACES[s - 1]
    pts = np.array([ncoord[el_dict[lab][i]] for i in f_idx])
    r_vals = np.hypot(pts[:, 0] - LOAD['x'], pts[:, 2] - LOAD['z'])
    if (np.abs(r_vals - LOAD['r']) <= 0.15).all() and (np.abs(pts[:, 1]) <= 4.5).all():
        ring_surf.append((lab, s))

# Exact topological shell separation of SKIN_FREE into outer shell vs SKIN_INNER cavity shell(s)
edge_to_faces = {}
free_tri_nodes = []
for f_i, (lab, s) in enumerate(free):
    fn = [el_dict[lab][k] for k in FACES[s - 1]]
    free_tri_nodes.append(fn)
    for a, b in ((fn[0], fn[1]), (fn[1], fn[2]), (fn[2], fn[0])):
        ek = (a, b) if a < b else (b, a)
        edge_to_faces.setdefault(ek, []).append(f_i)

visited = [False] * len(free)
shells = []
for start in range(len(free)):
    if visited[start]:
        continue
    comp = []
    stack = [start]
    visited[start] = True
    while stack:
        cur = stack.pop()
        comp.append(cur)
        fn = free_tri_nodes[cur]
        for a, b in ((fn[0], fn[1]), (fn[1], fn[2]), (fn[2], fn[0])):
            ek = (a, b) if a < b else (b, a)
            for nb in edge_to_faces[ek]:
                if not visited[nb]:
                    visited[nb] = True
                    stack.append(nb)
    shells.append(comp)

# Largest surface-node bounding-span shell is outer bracket shell; remaining shells are inner cavities
shells.sort(key=lambda c: len(c), reverse=True)
print('Free boundary topological shells:', [len(c) for c in shells])
assert len(shells) >= 2, 'Expected outer shell + at least 1 inner cavity shell!'
skin_inner = [free[i] for comp in shells[1:] for i in comp]


def rows(ids):
    return [', '.join(str(v) for v in ids[a:a + 16]) for a in range(0, len(ids), 16)]


w = ['** Verified skin_v2, seed %.2f dev %.3f, %s' % (SEED, DEV, STEP), '*Node']
w += ['%d, %.6f, %.6f, %.6f' % ((nid,) + tuple(ncoord[nid])) for nid in used]
w.append('*Element, type=C3D10, elset=SKIN')
w += ['%d, %s' % (lab, ', '.join(str(c) for c in conn)) for lab, conn in elems]
w += ['*Nset, nset=BOLT_NODES'] + rows(bolt) + ['*Nset, nset=RING_NODES'] + rows(ring)
w += ['*Nset, nset=SYM_NODES'] + rows(sorted(set(sym_nodes) & set(used)))
w.append('*Surface, type=ELEMENT, name=SKIN_FREE')
w += ['%d, S%d' % f for f in free]
w.append('*Surface, type=ELEMENT, name=RING_SURF')
w += ['%d, S%d' % f for f in ring_surf]
w.append('*Surface, type=ELEMENT, name=SKIN_INNER')
w += ['%d, S%d' % f for f in skin_inner]
open('skin_mesh.inp', 'w').write('\n'.join(w) + '\n')

st = dict(
    seed=SEED, dev=DEV, min_size=MIN_SIZE, defillet_r=DEFILLET_R, defillet_faces=n_defillet,
    poor_skin_tets=bad_skin, poor_skin_tets_half=bad_half,
    cae_bad_half_18pt=len(cae_bad_half), relaxed_midnodes=len(relaxed_nodes),
    remaining_bad_half_18pt=remaining_bad,
    skin_elems=len(elems), skin_nodes=len(used), skin_vol_mm3=round(skin_vol, 2),
    free_faces=len(free), ring_surf_faces=len(ring_surf), skin_inner_faces=len(skin_inner),
    bolt_nodes=len(bolt), ring_nodes=len(ring), core_tets=len(ctet),
)
json.dump(st, open('skin_stats.json', 'w'), indent=2)
for _n in list(m.parts.keys()):
    if _n != br.name:
        del m.parts[_n]
mdb.saveAs(pathName=os.path.join(OUT, 'skin_geometry.cae'))
print('DONE skin_v2:', json.dumps(st, indent=2))
