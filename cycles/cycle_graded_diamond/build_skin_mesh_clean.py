# -*- coding: utf-8 -*-
"""Standalone cycle step 1: build an improved, mirror-symmetric, partitioned SKIN-ONLY mesh
(skin_mesh_clean/) catching both single-radius and mixed-radius R0.25 fillet strips.

Run:  abaqus cae noGUI=build_skin_mesh_clean.py
"""
from abaqus import *
from abaqusConstants import *
from caeModules import *
import json
import math
import os
import mesh
import numpy as np

OUT = os.environ.get(
    'SKIN_OUT',
    r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond\skin_mesh_clean',
)
HOLE_N = int(os.environ.get('SKIN_HOLE_N', '32'))
HOLE_MAX = float(os.environ.get('SKIN_HOLE_MAX', '0.6'))
STEP = r'C:\Users\ASUS\Desktop\Bracket_A_TopOpt_Ti64\03_abaqus\fusion_match\bracket_shell_and_core.step'
SEED = float(os.environ.get('SKIN_SEED', '1.6'))
MAX_SKIN_ELEMS = int(os.environ.get('SKIN_MAX_ELEMS', '700000'))
FULL = os.environ.get('SKIN_FULL', '1') == '1'
CUT = os.environ.get('SKIN_GEOM', 'cut') == 'cut'
DEFILLET_R = float(os.environ.get('SKIN_DEFILLET_R', '0.3'))
BOX_HALF = float(os.environ.get('SKIN_BOX_HALF', '6.0'))
BOX = os.environ.get('SKIN_BOX_PARTS', 'xyz')
VT_EDGE = float(os.environ.get('SKIN_VT_EDGE', '0.5'))
DEV = float(os.environ.get('SKIN_DEV', '0.05'))
SLIVER_AR = float(os.environ.get('SKIN_SLIVER_AR', '5'))

VOL = dict(SHELL=47651.0, CORE=56000.0)
BOLTS = [(9.5, 9.5), (9.5, -9.5), (47.5, 9.5), (47.5, -9.5)]
R_BOLT, Z_BOLT, R_BORE = 2.6, (14.0, 17.0), 4.75
LOAD = dict(x=111.0, z=14.0, r=8.0)

if not os.path.exists(OUT):
    os.makedirs(OUT)
assert not os.path.exists(os.path.join(OUT, 'skin_mesh.inp')), 'skin mesh already exists; refusing to overwrite ' + OUT
os.chdir(OUT)

m = mdb.models['Model-1']
g = mdb.openStep(STEP, scaleFromFile=OFF)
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
assert len(cv) == 2 and abs(min(cv) - VOL['CORE']) / VOL['CORE'] < 0.02, 'unexpected bracket cells %s' % cv
k_cav = cv.index(min(cv))
br.RemoveCells(cellList=br.cells[k_cav:k_cav + 1])
keep = set(br.cells[0].getFaces())
stray = [br.faces[i] for i in range(len(br.faces)) if i not in keep]
if stray:
    br.RemoveFaces(faceList=stray, deleteCells=False)

if CUT:
    _a = m.rootAssembly
    _iF = _a.Instance(name='FILLED', part=br, dependent=ON)
    _iC = _a.Instance(name='CAVITY', part=core_geo, dependent=ON)
    _a.InstanceFromBooleanCut(name='SKIN', instanceToBeCut=_iF, cuttingInstances=(_iC,), originalInstances=SUPPRESS)
    br = m.parts['SKIN']
    assert len(br.cells) == 1 and abs(br.getVolume() - VOL['SHELL']) / VOL['SHELL'] < 0.002, \
        'skin cut: cells %d vol %.1f' % (len(br.cells), br.getVolume())
    print('skin solid by Boolean cut: %.1f mm3' % br.getVolume())

# Enhanced de-fillet virtual topology: catches BOTH single-radius R<=0.30 rounds AND mixed-radius
# R0.25 transition faces (e.g. faces 29/39 with [0.25, 6.0, 6.25]), suppressing boundary edges
# (> 0.60 mm) along those narrow 0.25 mm strips while protecting true hole/bore arcs.
n_defillet = 0
if DEFILLET_R > 0:
    ign = []
    ign_seen = set()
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
    print('de-fillet (enhanced virtual): %d faces with R <= %.2f, %d boundary edges ignored' % (n_defillet, DEFILLET_R, len(ign)))

bb = br.cells.getBoundingBox()
assert abs(bb['low'][1] + bb['high'][1]) < 0.01, 'bracket not symmetric about y=0: %s' % bb
dp = br.DatumPlaneByPrincipalPlane(principalPlane=XZPLANE, offset=0.0)
br.PartitionCellByDatumPlane(datumPlane=br.datums[dp.id], cells=br.cells)
assert len(br.cells) == 2, 'y=0 partition gave %d cells' % len(br.cells)

N_PART = 0
_xs = sorted(set(bx for bx, _ in BOLTS))
_ys = sorted(set(abs(by) for _, by in BOLTS))
ALL_PLANES = {
    'x': tuple((YZPLANE, x + s) for x in _xs for s in (-BOX_HALF, BOX_HALF)),
    'y': tuple((XZPLANE, sg * (y + s)) for y in _ys for s in (-BOX_HALF, BOX_HALF) for sg in (-1, 1)),
    'z': ((XYPLANE, 20.0),),
}
if BOX not in ('', '0'):
    for plane, off in [pl for k in BOX for pl in ALL_PLANES[k]]:
        d = br.DatumPlaneByPrincipalPlane(principalPlane=plane, offset=off)
        try:
            br.PartitionCellByDatumPlane(datumPlane=br.datums[d.id], cells=br.cells)
            N_PART += 1
        except Exception as ex:
            print('partition %s %.1f skipped: %s' % (plane, off, ex))
    print('box partitions (%s): %d, cells now %d' % (BOX, N_PART, len(br.cells)))

br.createVirtualTopology(
    mergeShortEdges=True, shortEdgeThreshold=VT_EDGE,
    mergeSmallFaces=True, smallFaceAreaThreshold=VT_EDGE ** 2 * 2,
    mergeSliverFaces=True, faceAspectRatioThreshold=SLIVER_AR,
    mergeSmallAngleFaces=False, mergeThinStairFaces=False,
    ignoreRedundantEntities=True, cornerAngleTolerance=30.0, applyBlendControls=False,
)
half = [c for c in br.cells if c.pointOn[0][1] > 0]
assert len(half) >= 1 and len(half) * 2 == len(br.cells), 'y>0 cells %d of %d (not symmetric)' % (len(half), len(br.cells))

br.seedPart(size=SEED, deviationFactor=DEV, minSizeFactor=0.08)
HOLE_R = (2.6, 4.75, 8.0)
n_hole = {}
for e in br.edges:
    try:
        r = e.getRadius()
    except Exception:
        continue
    for R in HOLE_R:
        if abs(r - R) < 0.01:
            br.seedEdgeBySize(
                edges=(e,), size=min(HOLE_MAX, 2 * math.pi * R / HOLE_N),
                deviationFactor=0.02, constraint=FINER,
            )
            n_hole[R] = n_hole.get(R, 0) + 1
print('hole edge seeds:', n_hole)
assert all(R in n_hole for R in HOLE_R), 'missing hole circles %s' % n_hole

br.setMeshControls(regions=br.cells, elemShape=TET, technique=FREE, allowMapped=False)
br.setElementType(regions=(br.cells,), elemTypes=(mesh.ElemType(elemCode=C3D10, elemLibrary=STANDARD),))
br.generateMesh(regions=half)

QUAL = {}
for crit, thr in ((SHAPE_FACTOR, 0.01), (SMALL_ANGLE, 10.0), (LARGE_ANGLE, 160.0)):
    r = br.verifyMeshQuality(criterion=crit, threshold=thr)
    QUAL[str(crit)] = set(e.label for e in r['failedElements'])
print('mesh quality (half):', dict((k, len(v)) for k, v in QUAL.items()))

core_geo.seedPart(size=1.6, deviationFactor=0.05, minSizeFactor=0.08)
core_geo.setMeshControls(regions=core_geo.cells, elemShape=TET, technique=FREE)
core_geo.setElementType(regions=(core_geo.cells,), elemTypes=(mesh.ElemType(elemCode=C3D4, elemLibrary=STANDARD),))
core_geo.generateMesh()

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

NH = len(elems)
if FULL:
    NOFF, EOFF = max(ncoord), max(l for l, _ in elems)
    mir = {}
    for k, c in list(ncoord.items()):
        mir[k] = k if c[1] == 0.0 else k + NOFF
        if c[1] != 0.0:
            ncoord[k + NOFF] = [c[0], -c[1], c[2]]
    PERM = (0, 2, 1, 3, 6, 5, 4, 7, 9, 8)
    elems += [(l + EOFF, [mir[conn[i]] for i in PERM]) for l, conn in elems]

P = np.array([[ncoord[c] for c in conn[:4]] for _, conn in elems])
cen = P.mean(1)
vol = np.abs(np.einsum('ij,ij->i', P[:, 1] - P[:, 0], np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 0]))) / 6.0
if FULL:
    sv = np.einsum('ij,ij->i', P[:, 1] - P[:, 0], np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 0]))
    assert ((sv[:NH] > 0) == (sv[NH:] > 0)).all(), 'mirrored tets changed orientation'

skin_vol = float(vol.sum())
FRAC = 1.0 if FULL else 0.5
assert abs(skin_vol - FRAC * VOL['SHELL']) / (FRAC * VOL['SHELL']) < 0.05, 'skin vol off: %.1f' % skin_vol
assert len(elems) <= MAX_SKIN_ELEMS, 'skin has %d elements (limit %d)' % (len(elems), MAX_SKIN_ELEMS)

skin_set = set(l for l, _ in elems)
bad = set()
for v in QUAL.values():
    bad |= v
bad_half = len(bad & skin_set)
bad_skin = bad_half * (2 if FULL else 1)
print('poor-quality skin tets (full): %d (half: %d)' % (bad_skin, bad_half))
_lab2i = dict((l, i) for i, (l, _) in enumerate(elems))
json.dump([[round(float(v), 2) for v in cen[_lab2i[l]]] for l in sorted(bad & skin_set)], open('poor_tets_xyz.json', 'w'))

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
assert len(bolt) >= 50 and len(ring) >= 50, 'too few BC nodes: bolts %d ring %d' % (len(bolt), len(ring))


def rows(ids):
    return [', '.join(str(v) for v in ids[a:a + 16]) for a in range(0, len(ids), 16)]


w = ['** Improved clean frozen skin mesh, seed %.2f mm, %s' % (SEED, STEP), '*Node']
w += ['%d, %.6f, %.6f, %.6f' % ((nid,) + tuple(ncoord[nid])) for nid in used]
w.append('*Element, type=C3D10, elset=SKIN')
w += ['%d, %s' % (lab, ', '.join(str(c) for c in conn)) for lab, conn in elems]
w += ['*Nset, nset=BOLT_NODES'] + rows(bolt) + ['*Nset, nset=RING_NODES'] + rows(ring)
w += ['*Nset, nset=SYM_NODES'] + rows(sorted(set(sym_nodes) & set(used)))
w.append('*Surface, type=ELEMENT, name=SKIN_FREE')
w += ['%d, S%d' % f for f in free]
open('skin_mesh.inp', 'w').write('\n'.join(w) + '\n')

st = dict(
    box_half=BOX_HALF, geom='cut', box_partitions=N_PART, cells=len(br.cells),
    defillet_r=DEFILLET_R, defillet_faces=n_defillet, poor_skin_tets=bad_skin,
    poor_skin_tets_half=bad_half, dev=DEV, vt_edge=VT_EDGE, sliver_ar=SLIVER_AR,
    hole_n=HOLE_N, hole_max=HOLE_MAX, half_model=not FULL,
    hole_seeds=dict((str(k), v) for k, v in n_hole.items()), seed=SEED,
    skin_elems=len(elems), skin_nodes=len(used), skin_vol_mm3=round(skin_vol, 1),
    free_faces=len(free), bolt_nodes=len(bolt), ring_nodes=len(ring), core_tets=len(ctet),
    max_node_label=max(used), max_elem_label=max(l for l, _ in elems),
    mean_tet_edge_mm=round(float((6 * np.sqrt(2) * vol.mean()) ** (1 / 3.0)), 3),
)
json.dump(st, open('skin_stats.json', 'w'), indent=2)
for _n in list(m.parts.keys()):
    if _n != br.name:
        del m.parts[_n]
mdb.saveAs(pathName=os.path.join(OUT, 'skin_geometry.cae'))
print('DONE skin_mesh_clean | elems:', len(elems), '| poor_skin_tets:', bad_skin)
