# -*- coding: utf-8 -*-
"""Cycle 8 step 1: build the SKIN-ONLY mesh once and freeze it (skin_mesh.inp), reused unchanged by every later run.

Run:  abaqus cae noGUI=build_skin_mesh_baseline.py      (env SKIN_SEED, default 1.0 mm)
Same STEP / import / centroid tagging as optimize_core_05_anisotropic.py, but at a finer seed, and the core tets are dropped:
the core becomes a real-geometry voxel lattice (build_lattice_voxels.py) tied to the skin's free faces.
Outputs in cycles/cycle8_real_lattice/skin_mesh/:
  skin_mesh.inp   *Node / *Element C3D10 (elset SKIN) / nsets BOLT_NODES, RING_NODES / *Surface SKIN_FREE
  core_tets.npy   (n,4,3) corner coords of the CAD cavity tets (point-in-core test for the voxel lattice)
  skin_stats.json
shortcut: the skin's inner boundary is centroid-tagged (stair-stepped at the seed size); upgrade to two closed Fusion
solids (see memory split-skin-and-lattice-parts) when Fusion is reachable.
"""
from abaqus import *
from abaqusConstants import *
from caeModules import *
import mesh, json, math, os
import numpy as np

PROJECT_ROOT = os.environ.get(
    'LATTICE_PROJECT_ROOT',
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    if '__file__' in globals() else os.getcwd()
)
CAD_DIR = os.environ.get(
    'BRACKET_CAD_DIR',
    os.path.join(os.path.expanduser('~'), 'Desktop', 'Bracket_A_TopOpt_Ti64', '03_abaqus', 'fusion_match')
)
OUT = os.path.join(os.path.join(PROJECT_ROOT, 'cycles', 'cycle8_real_lattice'),
                   os.environ.get('SKIN_OUT', 'skin_mesh'))
HOLE_N = int(os.environ.get('SKIN_HOLE_N', '48'))          # elements around each hole circle
HOLE_MAX = float(os.environ.get('SKIN_HOLE_MAX', '0.6'))   # max element size on hole circles (mm)
STEP = os.path.join(CAD_DIR, 'bracket_shell_and_core.step')
SEED = float(os.environ.get('SKIN_SEED', '1.0'))
MAX_SKIN_ELEMS = int(os.environ.get('SKIN_MAX_ELEMS', '700000'))
VOL = dict(SHELL=47651.0, CORE=56000.0)
BOLTS = [(9.5, 9.5), (9.5, -9.5), (47.5, 9.5), (47.5, -9.5)]
R_BOLT, Z_BOLT, R_BORE = 2.6, (14.0, 17.0), 4.75
LOAD = dict(x=111.0, z=14.0, r=8.0)
if not os.path.exists(OUT):
    os.makedirs(OUT)
assert not os.path.exists(os.path.join(OUT, 'skin_mesh.inp')), 'skin mesh is frozen; refusing to overwrite ' + OUT
os.chdir(OUT)

m = mdb.models['Model-1']
g = mdb.openStep(STEP, scaleFromFile=OFF)
parts = [m.PartFromGeometryFile(name='B%d' % i, geometryFile=g, bodyNum=i + 1, scale=10.0, combine=False,
                                dimensionality=THREE_D, type=DEFORMABLE_BODY) for i in range(2)]
bbs = [p.cells.getBoundingBox() for p in parts]
spans = [bb['high'][0] - bb['low'][0] for bb in bbs]
br, core_geo = (parts[0], parts[1]) if spans[0] > spans[1] else (parts[1], parts[0])
cv = [br.getVolume(cells=br.cells[k:k + 1]) for k in range(len(br.cells))]
assert len(cv) == 2 and abs(min(cv) - VOL['CORE']) / VOL['CORE'] < 0.02, 'unexpected bracket cells %s' % cv
k_cav = cv.index(min(cv))
br.RemoveCells(cellList=br.cells[k_cav:k_cav + 1])
keep = set(br.cells[0].getFaces())
stray = [br.faces[i] for i in range(len(br.faces)) if i not in keep]
if stray:
    br.RemoveFaces(faceList=stray, deleteCells=False)

# REAL SKIN SOLID (user 2026-11-28): Boolean cut filled solid minus the CAD cavity gives a hollow 2 mm skin part
# (1 cell, 47,651.1 mm3 = Fusion), so it can be partitioned and meshed on its own. SKIN_GEOM=tag keeps the old
# centroid-tagging of a filled-solid mesh.
CUT = os.environ.get('SKIN_GEOM', 'cut') == 'cut'
if CUT:
    _a = m.rootAssembly
    _iF = _a.Instance(name='FILLED', part=br, dependent=ON)
    _iC = _a.Instance(name='CAVITY', part=core_geo, dependent=ON)
    _a.InstanceFromBooleanCut(name='SKIN', instanceToBeCut=_iF, cuttingInstances=(_iC,), originalInstances=SUPPRESS)
    br = m.parts['SKIN']
    assert len(br.cells) == 1 and abs(br.getVolume() - VOL['SHELL']) / VOL['SHELL'] < 0.002,         'skin cut: cells %d vol %.1f' % (len(br.cells), br.getVolume())
    print('skin solid by Boolean cut: %.1f mm3' % br.getVolume())

# De-fillet (user 2026-11-28): the 16 R0.25 edge rounds on the outer side walls (y = +-19) are far below the mesh
# size and only produce sliver tets. CAD healing (RemoveFaces / ReplaceFaces / RepairSmallFaces) failed or changed the
# volume by up to 255 mm3 per face, so the rounds are kept in the geometry and their long boundary edges are IGNORED
# (virtual topology): each round merges with its neighbour faces and the mesh crosses it like a sharp edge line.
DEFILLET_R = float(os.environ.get('SKIN_DEFILLET_R', '0.3'))
n_defillet = 0
if DEFILLET_R > 0:
    ign = []
    for f in br.faces:
        rr, lines = set(), []
        for ei in f.getEdges():
            try:
                rr.add(round(br.edges[ei].getRadius(), 3))
            except Exception:
                lines.append(br.edges[ei])
        if len(rr) == 1 and list(rr)[0] <= DEFILLET_R:
            n_defillet += 1
            ign += lines
    if ign:
        br.ignoreEntity(entities=tuple(ign))
    print('de-fillet (virtual): %d rounds R <= %.2f merged, %d edges ignored' % (n_defillet, DEFILLET_R, len(ign)))

# SYMMETRIC skin mesh (user 2026-11-28): the bracket is symmetric about y = 0. Cut at y = 0, mesh the y >= 0 half only,
# The analysis is a HALF model with a y = 0 symmetry BC (user 2026-11-28, RAM limit). SKIN_FULL=1 mirrors the half in
# numpy instead (nodes on the plane shared), giving an exactly symmetric full mesh.
FULL = os.environ.get('SKIN_FULL', '0') == '1'
bb = br.cells.getBoundingBox()
assert abs(bb['low'][1] + bb['high'][1]) < 0.01, 'bracket not symmetric about y=0: %s' % bb
dp = br.DatumPlaneByPrincipalPlane(principalPlane=XZPLANE, offset=0.0)
br.PartitionCellByDatumPlane(datumPlane=br.datums[dp.id], cells=br.cells)
assert len(br.cells) == 2, 'y=0 partition gave %d cells' % len(br.cells)
# Bolt-hole box partitions copied from the user's earlier model (Final/Models/bracket_4000_smooth_medium.cae, 9 datum
# planes): a 10 x 10 mm box around each bolt (x 4.5/14.5/42.5/52.5, y +-4.5/+-14.5) and z = 20 above the short holes.
# They give the mesher regular regions around the holes. SKIN_BOX_PARTS=0 turns them off.
N_PART = 0
# box half-width: the earlier model used 5 mm (planes 0.25 mm off the R4.75 bore tangents -> 925 sliver tets on y=4.5);
# 6 mm keeps 1.25 mm clearance to the bores and 1.5 mm to the inner skin walls (x=2, y=+-17).
BOX_HALF = float(os.environ.get('SKIN_BOX_HALF', '6.0'))
_xs = sorted(set(bx for bx, _ in BOLTS)); _ys = sorted(set(abs(by) for _, by in BOLTS))
ALL_PLANES = {'x': tuple((YZPLANE, x + s) for x in _xs for s in (-BOX_HALF, BOX_HALF)),
              'y': tuple((XZPLANE, sg * (y + s)) for y in _ys for s in (-BOX_HALF, BOX_HALF) for sg in (-1, 1)),
              'z': ((XYPLANE, 20.0),)}
BOX = os.environ.get('SKIN_BOX_PARTS', 'xyz' if CUT else '')   # any of x, y, z; default none: with the 2 mm skin inside a filled solid they cut thin slabs (1346 poor tets vs 100)
if BOX not in ('', '0'):
    for plane, off in [pl for k in BOX for pl in ALL_PLANES[k]]:
        d = br.DatumPlaneByPrincipalPlane(principalPlane=plane, offset=off)
        try:
            br.PartitionCellByDatumPlane(datumPlane=br.datums[d.id], cells=br.cells)
            N_PART += 1
        except Exception as ex:
            print('partition %s %.1f skipped: %s' % (plane, off, ex))
    print('box partitions (%s): %d, cells now %d' % (BOX, N_PART, len(br.cells)))
# Merge CAD slivers (0.05-0.4 mm arcs / edges, < 0.5 mm2 faces) with virtual topology; the holes stay true arcs.
VT_EDGE = float(os.environ.get('SKIN_VT_EDGE', '0.5'))     # virtual-topology short-edge / small-face size (mm)
DEV = float(os.environ.get('SKIN_DEV', '0.05'))            # curvature deviation factor (smaller = smoother fillets)
br.createVirtualTopology(mergeShortEdges=True, shortEdgeThreshold=VT_EDGE, mergeSmallFaces=True,
                         smallFaceAreaThreshold=VT_EDGE ** 2 * 2, mergeSliverFaces=True, faceAspectRatioThreshold=float(os.environ.get('SKIN_SLIVER_AR', '10')),
                         mergeSmallAngleFaces=False, mergeThinStairFaces=False, ignoreRedundantEntities=True,
                         cornerAngleTolerance=30.0, applyBlendControls=False)
half = [c for c in br.cells if c.pointOn[0][1] > 0]
assert len(half) >= 1 and len(half) * 2 == len(br.cells), 'y>0 cells %d of %d (not symmetric)' % (len(half), len(br.cells))
br.seedPart(size=SEED, deviationFactor=DEV, minSizeFactor=0.08)
# Local refinement as in the first model's finest converged mesh (fusion_match seed_1.25_local0.5_4: 0 distorted,
# skin p99.9 within 2.6 %): edges within LOCAL_R of the 4 short bolt holes and of the R8 load bore get LOCAL_SEED.
LOCAL_SEED = float(os.environ.get('SKIN_LOCAL_SEED', '0'))
LOCAL_R = float(os.environ.get('SKIN_LOCAL_R', '4.0'))


def near_hot(p):
    for x, y in BOLTS:
        if math.hypot(p[0] - x, p[1] - y) <= R_BOLT + LOCAL_R and Z_BOLT[0] - LOCAL_R <= p[2] <= Z_BOLT[1] + LOCAL_R:
            return True
    return math.hypot(p[0] - LOAD['x'], p[2] - LOAD['z']) <= LOAD['r'] + LOCAL_R


n_local = 0
if 0 < LOCAL_SEED < SEED:
    hot = [e for e in br.edges if near_hot(e.pointOn[0])]
    n_local = len(hot)
    assert hot, 'no edges found near the bolt holes / load bore'
    br.seedEdgeBySize(edges=hot, size=LOCAL_SEED, deviationFactor=0.05, minSizeFactor=0.08, constraint=FINER)
print('local refinement: %d edges at %.2f mm within %.1f mm of holes/bore' % (n_local, LOCAL_SEED, LOCAL_R))
# fine seeds on the 4 bolt holes (R2.60 + R4.75 bores) and the R8 load bore: >= 48 elements around, max 0.6 mm
HOLE_R = (2.6, 4.75, 8.0)
n_hole = {}
for e in br.edges:
    try:
        r = e.getRadius()
    except Exception:
        continue
    for R in HOLE_R:
        if abs(r - R) < 0.01:
            br.seedEdgeBySize(edges=(e,), size=min(HOLE_MAX, 2 * math.pi * R / HOLE_N), deviationFactor=0.02,
                              constraint=FINER)
            n_hole[R] = n_hole.get(R, 0) + 1
print('hole edge seeds:', n_hole)
assert all(R in n_hole for R in HOLE_R), 'missing hole circles %s' % n_hole
br.setMeshControls(regions=br.cells, elemShape=TET, technique=FREE, allowMapped=os.environ.get('SKIN_MAPPED', '0') == '1')
br.setElementType(regions=(br.cells,), elemTypes=(mesh.ElemType(elemCode=C3D10, elemLibrary=STANDARD),))
br.generateMesh(regions=half)
# mesh quality of the half mesh (same limits as the Abaqus datacheck: quality 0.01, angles 10-160 deg)
QUAL = {}
for crit, thr in ((SHAPE_FACTOR, 0.01), (SMALL_ANGLE, 10.0), (LARGE_ANGLE, 160.0)):
    r = br.verifyMeshQuality(criterion=crit, threshold=thr)
    QUAL[str(crit)] = set(e.label for e in r['failedElements'])
print('mesh quality (half, before skin tagging):', dict((k, len(v)) for k, v in QUAL.items()))
core_geo.seedPart(size=1.6, deviationFactor=0.05, minSizeFactor=0.08)
core_geo.setMeshControls(regions=core_geo.cells, elemShape=TET, technique=FREE)
core_geo.setElementType(regions=(core_geo.cells,), elemTypes=(mesh.ElemType(elemCode=C3D4, elemLibrary=STANDARD),))
core_geo.generateMesh()
print('filled bracket mesh: %d tets at seed %.2f' % (len(br.elements), SEED))

# point-in-core (vectorised): barycentric test of all centroids against each CAD cavity tet
ctet = np.array([[n.coordinates for n in e.getNodes()[:4]] for e in core_geo.elements])
np.save('core_tets.npy', ctet)
ncoord = dict((n.label, list(n.coordinates)) for n in br.nodes)
elems = [(e.label, [n.label for n in e.getNodes()]) for e in br.elements]
assert all(len(c) == 10 for _, c in elems), 'non-C3D10 elements in bracket mesh'
assert min(c[1] for c in ncoord.values()) > -1e-4, 'half mesh has nodes at y < 0'
for c in ncoord.values():
    if abs(c[1]) < 1e-5:
        c[1] = 0.0
sym_nodes = [k for k, c in ncoord.items() if c[1] == 0.0]
# mirror y -> -y; nodes on the plane are shared; tets are re-ordered (corners 2<->3) to keep a positive volume
NH = len(elems)
if FULL:
    NOFF, EOFF = max(ncoord), max(l for l, _ in elems)
    mir = {}
    for k, c in list(ncoord.items()):
        mir[k] = k if c[1] == 0.0 else k + NOFF
        if c[1] != 0.0:
            ncoord[k + NOFF] = [c[0], -c[1], c[2]]
    PERM = (0, 2, 1, 3, 6, 5, 4, 7, 9, 8)   # C3D10 order after swapping corners 2 and 3
    elems += [(l + EOFF, [mir[conn[i]] for i in PERM]) for l, conn in elems]
print('%s mesh: %d tets, %d nodes (%d on the y=0 plane)' % ('mirrored full' if FULL else 'half', len(elems),
                                                            len(ncoord), len(sym_nodes)))
P = np.array([[ncoord[c] for c in conn[:4]] for _, conn in elems])
cen = P.mean(1)
vol = np.abs(np.einsum('ij,ij->i', P[:, 1] - P[:, 0], np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 0]))) / 6.0
G = 3.0
key = np.floor(cen / G).astype(np.int64)
buckets = {}
for i, k in enumerate(map(tuple, key)):
    buckets.setdefault(k, []).append(i)
in_core = np.zeros(len(cen), dtype=bool)
for t in ctet:
    lo, hi = np.floor(t.min(0) / G).astype(int), np.floor(t.max(0) / G).astype(int)
    idx = [i for a in range(lo[0], hi[0] + 1) for b in range(lo[1], hi[1] + 1) for c in range(lo[2], hi[2] + 1)
           for i in buckets.get((a, b, c), ())]
    if not idx:
        continue
    idx = np.array(idx)
    T = np.array([t[1] - t[0], t[2] - t[0], t[3] - t[0]]).T
    if abs(np.linalg.det(T)) < 1e-12:
        continue
    q = (cen[idx] - t[0]).dot(np.linalg.inv(T).T)
    in_core[idx[(q >= -1e-9).all(1) & (q.sum(1) <= 1 + 1e-9)]] = True
if FULL:
    in_core[NH:] = in_core[:NH]               # tag the half, copy to the mirror (keeps the skin exactly symmetric)
    sv = np.einsum('ij,ij->i', P[:, 1] - P[:, 0], np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 0]))
    assert ((sv[:NH] > 0) == (sv[NH:] > 0)).all(), 'mirrored tets changed orientation'
if CUT:
    in_core[:] = False                        # every tet belongs to the skin solid
skin_idx = np.flatnonzero(~in_core)
skin_vol, core_vol = float(vol[skin_idx].sum()), float(vol[in_core].sum())
print('skin %d tets %.0f mm3 (Fusion %.0f) | dropped core %d tets %.0f mm3 (Fusion %.0f)' % (
    len(skin_idx), skin_vol, VOL['SHELL'], int(in_core.sum()), core_vol, VOL['CORE']))
FRAC = 1.0 if FULL else 0.5
assert abs(skin_vol - FRAC * VOL['SHELL']) / (FRAC * VOL['SHELL']) < 0.10, 'skin tagging off by >10%'
assert len(skin_idx) <= MAX_SKIN_ELEMS, 'skin has %d elements (limit %d)' % (len(skin_idx), MAX_SKIN_ELEMS)

skin = [elems[i] for i in skin_idx]
skin_set = set(l for l, _ in skin)
bad = set()
for v in QUAL.values():
    bad |= v
bad_skin = len(bad & skin_set) * (2 if FULL else 1)   # mirrored copies share the quality
print('poor-quality skin tets: %d' % bad_skin)
_lab2i = dict((l, i) for i, (l, _) in enumerate(elems))
json.dump([[round(float(v), 2) for v in cen[_lab2i[l]]] for l in sorted(bad & skin_set)], open('poor_tets_xyz.json', 'w'))
used = sorted(set(c for _, conn in skin for c in conn))
# free faces of the skin tets (C3D10 faces: S1=1-2-3, S2=1-4-2, S3=2-4-3, S4=3-4-1)
FACES = ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0))
cnt = {}
for lab, conn in skin:
    for f in FACES:
        k = tuple(sorted(conn[i] for i in f))
        cnt[k] = cnt.get(k, 0) + 1
free = [(lab, s + 1) for lab, conn in skin for s, f in enumerate(FACES) if cnt[tuple(sorted(conn[i] for i in f))] == 1]

bolt, ring = [], []
for n in used:
    x, y, z = ncoord[n]
    for hx, hy in BOLTS:
        r = math.hypot(x - hx, y - hy)
        if (Z_BOLT[0] - 0.15 <= z <= Z_BOLT[1] + 0.15 and r <= R_BOLT + 0.15) or \
                (z > Z_BOLT[1] + 0.15 and R_BORE - 0.15 <= r <= R_BORE + 0.15):
            bolt.append(n)
            break
    if abs(y) <= 4.4 and math.hypot(x - LOAD['x'], z - LOAD['z']) <= LOAD['r'] + 0.15:
        ring.append(n)
assert len(bolt) >= 50 and len(ring) >= 50, 'too few BC nodes: bolts %d ring %d' % (len(bolt), len(ring))


def rows(ids):
    return [', '.join(str(v) for v in ids[a:a + 16]) for a in range(0, len(ids), 16)]


w = ['** Frozen skin mesh, seed %.2f mm, %s' % (SEED, STEP), '*Node']
w += ['%d, %.6f, %.6f, %.6f' % ((n,) + tuple(ncoord[n])) for n in used]
w.append('*Element, type=C3D10, elset=SKIN')
w += ['%d, %s' % (lab, ', '.join(str(c) for c in conn)) for lab, conn in skin]
w += ['*Nset, nset=BOLT_NODES'] + rows(bolt) + ['*Nset, nset=RING_NODES'] + rows(ring)
w += ['*Nset, nset=SYM_NODES'] + rows(sorted(set(sym_nodes) & set(used)))
w.append('*Surface, type=ELEMENT, name=SKIN_FREE')
w += ['%d, S%d' % f for f in free]
open('skin_mesh.inp', 'w').write('\n'.join(w) + '\n')
st = dict(box_half=BOX_HALF if BOX not in ('', '0') else None, geom='cut' if CUT else 'tag', box_partitions=N_PART, cells=len(br.cells), defillet_r=DEFILLET_R, defillet_faces=n_defillet, poor_skin_tets=bad_skin, dev=DEV, vt_edge=VT_EDGE, local_seed=LOCAL_SEED, local_r=LOCAL_R, local_edges=n_local, hole_n=HOLE_N, hole_max=HOLE_MAX,
          half_model=not FULL, hole_seeds=dict((str(k), v) for k, v in n_hole.items()), seed=SEED, skin_elems=len(skin), skin_nodes=len(used), skin_vol_mm3=round(skin_vol, 1),
          free_faces=len(free), bolt_nodes=len(bolt), ring_nodes=len(ring), core_tets=len(ctet),
          max_node_label=max(used), max_elem_label=max(l for l, _ in skin),
          mean_tet_edge_mm=round(float((6 * np.sqrt(2) * vol[skin_idx].mean()) ** (1 / 3.0)), 3))
json.dump(st, open('skin_stats.json', 'w'), indent=2)
print(json.dumps(st, indent=2))
# Keep the geometric SKIN part (partitions, seeds, y >= 0 half mesh) in a cae for viewing in Abaqus/CAE.
# The analysis models use the mirrored full orphan mesh from skin_mesh.inp (exact symmetry).
for _n in list(m.parts.keys()):
    if _n != br.name:
        del m.parts[_n]
mdb.saveAs(pathName=os.path.join(OUT, 'skin_geometry.cae'))
print('saved', os.path.join(OUT, 'skin_geometry.cae'))
