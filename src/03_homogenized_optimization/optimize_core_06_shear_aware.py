# -*- coding: utf-8 -*-
"""Stress-driven multi-zone lattice-only core optimizer for the Ti-6Al-4V LPBF bracket.

Run:  abaqus cae noGUI=optimize_core_06_shear_aware.py
Uses exact Fusion geometry (2 mm shell + full cavity core, bracket_shell_and_core.step),
exact 4 short bottom bolt holes (R=2.6 mm, z=14..17 mm), exact load (Fx=+4000, Fz=-4000 N),
and RVE-calibrated Ti64 (skin only) / Gyroid / I-WP material properties.
Skin (SHELL_E) stays solid Ti64; core (CORE_E) stays strictly on the lattice ladder.
"""
from abaqus import *
from abaqusConstants import *
from caeModules import *
import regionToolset, mesh, job, visualization, json, math, os

# Yield-strength set: env LATTICE_SY=new (RVE first-yield, default) or old (pre-RVE guesses). Each set gets its own folder.
SY_SET = os.environ.get('LATTICE_SY', 'new').lower()
assert SY_SET in ('old', 'new'), 'LATTICE_SY must be old or new, got %r' % SY_SET
PROJECT_ROOT = os.environ.get(
    'LATTICE_PROJECT_ROOT',
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    if '__file__' in globals() else os.getcwd()
)
CAD_DIR = os.environ.get(
    'BRACKET_CAD_DIR',
    os.path.join(os.path.expanduser('~'), 'Desktop', 'Bracket_A_TopOpt_Ti64', '03_abaqus', 'fusion_match')
)
HERE = os.path.join(PROJECT_ROOT, 'bracket_opt_cycle7_') + (
    'sanity' if os.environ.get('LATTICE_SANITY') else SY_SET)
STEP = os.path.join(CAD_DIR, 'bracket_shell_and_core.step')
if not os.path.exists(HERE):
    os.makedirs(HERE)
assert not os.path.exists(os.path.join(HERE, 'opt_history.json')), 'refusing to overwrite results in ' + HERE
os.chdir(HERE)
print('Yield set: %s -> %s' % (SY_SET, HERE))

CPUS = 4
SEED = 1.6          # mm C3D10 (~195k tets in the filled bracket)
MIN_FRAC = 0.08
TARGET_SF = 1.65    # margin above 1.50 to account for mesh refinement
HALO_MM = 2.5       # spatial smoothing radius around hot elements (move up by at most one step)
DEMOTE_MULT = 2.2   # demote one ladder step when SF > 2.2 * TARGET_SF and step > 0
MAX_ITERS = 6       # max optimization iterations after iter 0
# Cycle 2: multi-type lattice, one ladder per domain (domain_proposal/domain_seed_zones.json, user-approved 2026-11-25).
# Every ladder ends at GYR_080 (densest characterised lattice). The core is never TI64. All-hole support BC.
DOMAIN_LADDERS = {
    0: ['GYR_025', 'GYR_040', 'GYR_060', 'GYR_080'],   # D1 filler
    1: ['DIA_025', 'DIA_040', 'DIA_060', 'GYR_080'],   # D2 general: Diamond
    2: ['SWP_025', 'SWP_040', 'DIA_060', 'GYR_080'],   # D3 z-uniaxial hot: Schwarz P (cube axes = x/y/z)
    3: ['IWP_025', 'IWP_040', 'IWP_060', 'GYR_080'],   # D4 multiaxial hot: I-WP
}
DOMAIN_START = {0: 0, 1: 1, 2: 1, 3: 1}   # start: gyroid 0.25 / Diamond 0.40 / Schwarz P 0.40 / I-WP 0.40
LADDER = sorted(set(m for l in DOMAIN_LADDERS.values() for m in l))   # all materials used (for counts/sections)

# Top ladder step GYR_080 = real RVE data (see below); _power_law_extrap is kept but unused.
# GYR_080 uses real RVE data (rve_gyroid_080), no extrapolation.
def _power_law_extrap(xs, ys, x_new):
    lx = [math.log(x) for x in xs]
    ly = [math.log(y) for y in ys]
    n = float(len(lx))
    mx = 0.0
    my = 0.0
    for i in range(len(lx)):
        mx += lx[i]
        my += ly[i]
    mx /= n
    my /= n
    sxx = 0.0
    sxy = 0.0
    for i in range(len(lx)):
        dx = lx[i] - mx
        sxx += dx * dx
        sxy += dx * (ly[i] - my)
    b = sxy / sxx
    a = my - b * mx
    return math.exp(a + b * math.log(x_new))

_GYR_RHO = (0.25, 0.40, 0.60)
_GYR_080_E = 66140.6   # RVE rve_gyroid_080 (rho 0.796), rve_benchmark_summary.json
_GYR_080_SY_OLD = 189.5  # Gibson-Ashby 0.30*882.5*0.80^1.5 (old set convention)
_GYR_080_SY_NEW = 277.2  # RVE first-yield, rve_strength_summary.json

# RVE-calibrated materials (mm-N-MPa-tonne). E from rve_check stiffness runs;
# GYR_080 E and sy come from the rve_gyroid_080 RVE (rho 0.796).
# (E MPa, sy MPa first yield, achieved rho) from rve_sweep/RVE_SWEEP.md + rve_check (gyroid); isotropic elastic, nu 0.30.
_RVE = {'GYR_025': (8690.6, 57.4, 0.2569), 'GYR_040': (18103.1, 95.1, 0.4059), 'GYR_060': (35778.1, 159.2, 0.5979),
        'GYR_080': (66140.6, 277.2, 0.796),
        'DIA_025': (13110.0, 75.33, 0.2646), 'DIA_040': (22170.0, 128.1, 0.403), 'DIA_060': (41040.0, 208.6, 0.5998),
        'SWP_025': (6314.0, 54.9, 0.25), 'SWP_040': (14730.0, 95.01, 0.3856),
        'IWP_025': (10550.0, 65.34, 0.2471), 'IWP_040': (23430.0, 119.4, 0.4023), 'IWP_060': (44470.0, 208.6, 0.5969)}
MATS = {'TI64': dict(E=113763.35, nu=0.35, rho=4.43e-9, sy=882.528, rel_rho=1.00)}
for _k, (_E, _sy, _r) in _RVE.items():
    MATS[_k] = dict(E=_E, nu=0.30, rho=4.43e-9 * _r, sy=_sy, rel_rho=_r)
assert all(m in MATS for l in DOMAIN_LADDERS.values() for m in l), 'ladder material without RVE data'
# new = first-yield macro strength from rve_check/rve_strength_summary.json (sigma_y_max, interior >=0.5 mm,
# linear-elastic, uniaxial z-compression); old = pre-RVE values (GYR_040 = Fusion's 66.98).
# GYR_080 sy: new = RVE first-yield, old = Gibson-Ashby convention.
ALPHA_HOT, ALPHA_REST = 0.69, 0.45   # measured in cycle 2 (median log-stress / log-E change)
LATTICE_MATS = [k for k in sorted(_RVE)]   # every characterised lattice may be chosen anywhere
assert SY_SET == 'new', 'cycle 2 uses RVE first-yield strengths only (LATTICE_SY=new)'

VOL = dict(SHELL=47651.0, CORE=56000.0)
BOLTS = [(9.5, 9.5), (9.5, -9.5), (47.5, 9.5), (47.5, -9.5)]
R_BOLT, Z_BOLT = 2.6, (14.0, 17.0)
R_BORE = 4.75   # upper bolt bore, fixed too (BC 'all hole')
LOAD = dict(x=111.0, z=14.0, r=8.0)
FORCE = (4000.0, 0.0, -4000.0)

m = mdb.models['Model-1']
g = mdb.openStep(STEP, scaleFromFile=OFF)
parts = [m.PartFromGeometryFile(name='B%d' % i, geometryFile=g, bodyNum=i + 1, scale=10.0, combine=False,
                                dimensionality=THREE_D, type=DEFORMABLE_BODY) for i in range(2)]
# The bracket body (STEP BREP_WITH_VOIDS) imports as 2 overlapping cells: a FILLED outer solid (~103,656 mm3) and the
# cavity (~56,005 mm3); the void is lost and Boolean cut / merge / AddCells do not restore it. Work-around (mesh split):
# mesh the filled outer solid as ONE conformal part and tag each tet CORE if its centroid lies inside the imported core
# body, else SHELL (Ti64). No tie needed (one mesh = perfect bond).
# shortcut: the 2 mm skin is only ~1-2 tets thick at SEED and its inner boundary is stair-stepped; re-export the STEP as
# two closed solids from Fusion if a resolved skin is needed.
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
print('Bracket part: cells=%d faces=%d (filled volume %.1f mm3)' % (len(br.cells), len(br.faces), br.getVolume()))

# periodic-BC RVE at rho~0.40 (2026-11-26): G13/E_z per lattice family, assumed density-independent
G_OVER_E = {'GYR': 8322.0 / 18833.0, 'DIA': 7972.0 / 22184.0, 'IWP': 7084.0 / 23718.0, 'SWP': 10299.0 / 18485.0}
for name, d in MATS.items():
    mt = m.Material(name=name)
    if name == 'TI64':
        mt.Elastic(table=((d['E'], d['nu']),))
    else:   # cycle 6: cubic anisotropy, G from periodic-BC RVEs (rve_pbc/PBC_SUMMARY.json): G = E * (G/E of the type)
        _g = d['E'] * G_OVER_E[name[:3]]
        mt.Elastic(type=ENGINEERING_CONSTANTS, table=((d['E'], d['E'], d['E'], 0.30, 0.30, 0.30, _g, _g, _g),))
    mt.Density(table=((d['rho'],),))
    m.HomogeneousSolidSection(name='Sec_' + name, material=name)

br.seedPart(size=SEED, deviationFactor=0.05, minSizeFactor=MIN_FRAC)
br.setMeshControls(regions=br.cells, elemShape=TET, technique=FREE)
br.setElementType(regions=(br.cells,), elemTypes=(mesh.ElemType(elemCode=C3D10, elemLibrary=STANDARD),))
br.generateMesh()
core_geo.seedPart(size=SEED, deviationFactor=0.05, minSizeFactor=MIN_FRAC)
core_geo.setMeshControls(regions=core_geo.cells, elemShape=TET, technique=FREE)
core_geo.setElementType(regions=(core_geo.cells,), elemTypes=(mesh.ElemType(elemCode=C3D4, elemLibrary=STANDARD),))
core_geo.generateMesh()

def tet_geom(pts):
    p0, p1, p2, p3 = pts
    ax, ay, az = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    bx, by, bz = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
    cx, cy, cz = p3[0] - p0[0], p3[1] - p0[1], p3[2] - p0[2]
    det = ax * (by * cz - bz * cy) - ay * (bx * cz - bz * cx) + az * (bx * cy - by * cx)
    cen = (0.25 * (p0[0] + p1[0] + p2[0] + p3[0]), 0.25 * (p0[1] + p1[1] + p2[1] + p3[1]),
           0.25 * (p0[2] + p1[2] + p2[2] + p3[2]))
    return cen, abs(det) / 6.0

# Point-in-core test against the core's own tet mesh (spatial hash of tet bounding boxes)
GRID = 3.0
core_tets = []
grid = {}
for e in core_geo.elements:
    pts = [n.coordinates for n in e.getNodes()[:4]]
    if len(pts) < 4:
        continue
    t = len(core_tets)
    core_tets.append(pts)
    lo = [int(math.floor(min(p[k] for p in pts) / GRID)) for k in range(3)]
    hi = [int(math.floor(max(p[k] for p in pts) / GRID)) for k in range(3)]
    for gx in range(lo[0], hi[0] + 1):
        for gy in range(lo[1], hi[1] + 1):
            for gz in range(lo[2], hi[2] + 1):
                grid.setdefault((gx, gy, gz), []).append(t)

def in_tet(q, pts, eps=1e-9):
    p0, p1, p2, p3 = pts
    m00, m01, m02 = p1[0] - p0[0], p2[0] - p0[0], p3[0] - p0[0]
    m10, m11, m12 = p1[1] - p0[1], p2[1] - p0[1], p3[1] - p0[1]
    m20, m21, m22 = p1[2] - p0[2], p2[2] - p0[2], p3[2] - p0[2]
    det = m00 * (m11 * m22 - m12 * m21) - m01 * (m10 * m22 - m12 * m20) + m02 * (m10 * m21 - m11 * m20)
    if abs(det) < 1e-14:
        return False
    rx, ry, rz = q[0] - p0[0], q[1] - p0[1], q[2] - p0[2]
    u = (rx * (m11 * m22 - m12 * m21) - m01 * (ry * m22 - m12 * rz) + m02 * (ry * m21 - m11 * rz)) / det
    v = (m00 * (ry * m22 - m12 * rz) - rx * (m10 * m22 - m12 * m20) + m02 * (m10 * rz - ry * m20)) / det
    w = (m00 * (m11 * rz - ry * m21) - m01 * (m10 * rz - ry * m20) + rx * (m10 * m21 - m11 * m20)) / det
    return u >= -eps and v >= -eps and w >= -eps and u + v + w <= 1 + eps

def in_core(q):
    key = (int(math.floor(q[0] / GRID)), int(math.floor(q[1] / GRID)), int(math.floor(q[2] / GRID)))
    for t in grid.get(key, ()):
        if in_tet(q, core_tets[t]):
            return True
    return False

shell_labels, el_labels, centroids, el_vols, shell_cen = [], [], [], [], []
shell_vol = 0.0
core_vol = 0.0
n_skip = 0
for e in br.elements:
    ns = e.getNodes()
    if len(ns) < 10:
        n_skip += 1
        continue
    cen, vol = tet_geom([n.coordinates for n in ns[:4]])
    if in_core(cen):
        el_labels.append(e.label)
        centroids.append(cen)
        el_vols.append(vol)
        core_vol += vol
    else:
        shell_labels.append(e.label)
        shell_cen.append(cen)
        shell_vol += vol
assert n_skip == 0, '%d non-C3D10 elements in bracket mesh' % n_skip
core_elems = el_labels
CORE_CAD = core_geo.getVolume()
print('Mesh split: %d tets -> SHELL %d tets %.1f mm3 (Fusion %.0f) | CORE %d tets %.1f mm3 (Fusion %.0f, CAD %.1f)' % (
    len(br.elements), len(shell_labels), shell_vol, VOL['SHELL'], len(el_labels), core_vol, VOL['CORE'], CORE_CAD))
assert abs(core_vol - CORE_CAD) / CORE_CAD < 0.05, 'core tagging off by >5%'
assert abs(shell_vol - VOL['SHELL']) / VOL['SHELL'] < 0.10, 'shell tagging off by >10%'
SHELL_SET = br.SetFromElementLabels(name='SHELL_E', elementLabels=shell_labels)

# Cycle 4 (user, 2026-11-25): THICKER SKIN AT THE ARM ROOT. Core elements in the arm-root/bend box whose centroid lies
# within SKIN_GROW_MM of a skin element centroid become solid Ti64 (= skin locally ~2 mm -> ~3.5 mm). Rest stays lattice.
SKIN_BOX = dict(x=(100.0, 121.0), z=(22.0, 75.0))      # arm root + bend, all y (hot elements were x 104-118, z 25-70)
SKIN_GROW_MM = float(os.environ.get('SKIN_GROW_MM', '1.8'))  # ~1 tet layer at the 1.6 mm seed
def _inbox(c, m=0.0):
    return SKIN_BOX['x'][0] - m <= c[0] <= SKIN_BOX['x'][1] + m and SKIN_BOX['z'][0] - m <= c[2] <= SKIN_BOX['z'][1] + m
_g, _G = {}, SKIN_GROW_MM
for c in shell_cen:
    if _inbox(c, _G):
        _g.setdefault((int(math.floor(c[0] / _G)), int(math.floor(c[1] / _G)), int(math.floor(c[2] / _G))), []).append(c)
SKIN_ADD = set()
for i, c in enumerate(centroids):
    if not _inbox(c):
        continue
    k = (int(math.floor(c[0] / _G)), int(math.floor(c[1] / _G)), int(math.floor(c[2] / _G)))
    hit = False
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for p in _g.get((k[0] + dx, k[1] + dy, k[2] + dz), ()):
                    if (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2 <= _G * _G:
                        hit = True
                        break
                if hit: break
            if hit: break
        if hit: break
    if hit:
        SKIN_ADD.add(i)
_add_vol = 0.0
for i in SKIN_ADD:
    _add_vol += el_vols[i]
print('Skin thickening: %d core elements -> Ti64, %.1f mm3 (%.1f g solid), box %s, grow %.1f mm' % (
    len(SKIN_ADD), _add_vol, _add_vol * 4.43e-3, SKIN_BOX, SKIN_GROW_MM))
assert 0 < len(SKIN_ADD) < 0.15 * len(centroids), 'skin thickening selected %d elements (expected a thin layer)' % len(SKIN_ADD)
json.dump(dict(labels=[el_labels[i] for i in sorted(SKIN_ADD)], centroids=[centroids[i] for i in sorted(SKIN_ADD)],
               added_mm3=_add_vol, box=SKIN_BOX, grow_mm=SKIN_GROW_MM), open('skin_add_preview.json', 'w'))
if os.environ.get('CYCLE4_PREVIEW'):
    print('PREVIEW ONLY: wrote skin_add_preview.json'); raise SystemExit(0)
br.SetFromElementLabels(name='CORE_E', elementLabels=el_labels)
_core_csys = br.DatumCsysByThreePoints(name='CoreGlobalAxes', coordSysType=CARTESIAN,   # lattice cube axes = global x/y/z
                                       origin=(0.0, 0.0, 0.0), point1=(1.0, 0.0, 0.0), point2=(0.0, 1.0, 0.0))
br.MaterialOrientation(region=br.sets['CORE_E'], orientationType=SYSTEM, localCsys=br.datums[_core_csys.id],
                       axis=AXIS_3, additionalRotationType=ROTATION_NONE, stackDirection=STACK_3)
del m.parts[core_geo.name]   # only needed for tagging

a = m.rootAssembly
a.DatumCsysByDefault(CARTESIAN)
iB = a.Instance(name='BR-1', part=br, dependent=ON)
m.StaticStep(name='Load', previous='Initial', nlgeom=OFF)

# Node-based BCs on the bracket mesh (bolt holes and ring bore are outer surfaces = shell)
bolt_labels = []
ring_labels = []
for n in br.nodes:
    x, y, z = n.coordinates
    # BC 'all hole' (user 2026-11-25): both cylinder faces of each bolt hole are fixed:
    # the short hole R 2.60 (z 14-17) AND the R 4.75 bore above it (z > 17); the z=17 shoulder ring is not fixed.
    for hx, hy in BOLTS:
        r = math.hypot(x - hx, y - hy)
        if (Z_BOLT[0] - 0.15 <= z <= Z_BOLT[1] + 0.15 and r <= R_BOLT + 0.15) or                 (z > Z_BOLT[1] + 0.15 and R_BORE - 0.15 <= r <= R_BORE + 0.15):
            bolt_labels.append(n.label)
            break
    if abs(y) <= 4.4 and math.hypot(x - LOAD['x'], z - LOAD['z']) <= LOAD['r'] + 0.15:
        ring_labels.append(n.label)

print('BC node counts: BOLTS=%d, RING=%d' % (len(bolt_labels), len(ring_labels)))
assert len(bolt_labels) >= 50, 'Too few bolt nodes: %d' % len(bolt_labels)
assert len(ring_labels) >= 50, 'Too few ring nodes: %d' % len(ring_labels)

br.SetFromNodeLabels(name='BOLT_NODES', nodeLabels=bolt_labels)
br.SetFromNodeLabels(name='RING_NODES', nodeLabels=ring_labels)
a.regenerate()

m.EncastreBC(name='Fixed', createStepName='Initial', region=iB.sets['BOLT_NODES'])

rp = a.ReferencePoint(point=(LOAD['x'], 0.0, LOAD['z']))
rpr = regionToolset.Region(referencePoints=(a.referencePoints[rp.id],))
m.Coupling(name='RingCoupling', controlPoint=rpr, surface=iB.sets['RING_NODES'],
           influenceRadius=WHOLE_SURFACE, couplingType=DISTRIBUTING, weightingMethod=UNIFORM,
           localCsys=None, u1=ON, u2=ON, u3=ON, ur1=ON, ur2=ON, ur3=ON)
m.ConcentratedForce(name='Force', createStepName='Load', region=rpr,
                    cf1=FORCE[0], cf2=FORCE[1], cf3=FORCE[2])

# Helper: spatial hash for fast halo dilation around hot-spot elements
def dilate_indices(idx_set, radius_mm):
    if not idx_set or radius_mm <= 0:
        return set(idx_set)
    cell = radius_mm
    grid = {}
    for idx in idx_set:
        x, y, z = centroids[idx]
        key = (int(math.floor(x / cell)), int(math.floor(y / cell)), int(math.floor(z / cell)))
        grid.setdefault(key, []).append((x, y, z))
    r2 = radius_mm * radius_mm
    out = set(idx_set)
    for i, (x, y, z) in enumerate(centroids):
        if i in out:
            continue
        gx, gy, gz = int(math.floor(x / cell)), int(math.floor(y / cell)), int(math.floor(z / cell))
        hit = False
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    pts = grid.get((gx + dx, gy + dy, gz + dz))
                    if pts:
                        for px, py, pz in pts:
                            if (x - px) ** 2 + (y - py) ** 2 + (z - pz) ** 2 <= r2:
                                hit = True
                                break
                    if hit:
                        break
                if hit:
                    break
            if hit:
                break
        if hit:
            out.add(i)
    return out

def assign_zones(zone_of_el):
    while len(br.sectionAssignments) > 0:
        del br.sectionAssignments[0]
    br.SectionAssignment(region=SHELL_SET, sectionName='Sec_TI64')
    by_mat = {}
    for i, mat_name in enumerate(zone_of_el):
        by_mat.setdefault(mat_name, []).append(el_labels[i])
    for mat_name, labels in by_mat.items():
        if not labels:
            continue
        eset = br.SetFromElementLabels(name='ESET_' + mat_name, elementLabels=labels)
        br.SectionAssignment(region=eset, sectionName='Sec_' + mat_name)
    a.regenerate()

def solve_and_eval(job_name, zone_of_el):
    assign_zones(zone_of_el)
    sta_path = job_name + '.sta'
    odb_path = job_name + '.odb'
    already_done = (os.path.exists(sta_path) and os.path.exists(odb_path)
                    and 'COMPLETED SUCCESSFULLY' in open(sta_path).read())
    if not already_done:
        j = mdb.Job(name=job_name, model='Model-1', numCpus=CPUS, numDomains=CPUS, scratch=HERE)
        j.submit()
        j.waitForCompletion()
        assert os.path.exists(sta_path) and 'COMPLETED SUCCESSFULLY' in open(sta_path).read(), (
            'Job %s did not complete cleanly' % job_name)

    o = session.openOdb(odb_path, readOnly=True)
    fr = o.steps['Load'].frames[-1]
    S = fr.fieldOutputs['S']

    # Shell stress (ignore bolt-hole edge singularity within 0.5 mm of fixed hole? report both raw and 99.95%)
    inst = o.rootAssembly.instances['BR-1']
    shell_vals = [float(v.mises) for v in S.getSubset(region=inst.elementSets['SHELL_E']).values]
    shell_vals.sort()
    shell_max = shell_vals[-1]
    shell_p999 = shell_vals[int(0.999 * len(shell_vals))]

    # Core per-element max von Mises across integration points
    core_el_vm = {}
    for v in S.getSubset(region=inst.elementSets['CORE_E']).values:
        el = v.elementLabel
        vm = float(v.mises)
        if el not in core_el_vm or vm > core_el_vm[el]:
            core_el_vm[el] = vm

    uvals = fr.fieldOutputs['U'].getSubset(region=inst).values
    umax = max(float(v.magnitude) for v in uvals)
    core_nodes = set()
    for e in inst.elementSets['CORE_E'].elements:
        core_nodes.update(e.connectivity)
    core_umax = max(float(v.magnitude) for v in uvals if v.nodeLabel in core_nodes)
    ring_u = [v.data for v in fr.fieldOutputs['U'].getSubset(region=inst.nodeSets['RING_NODES']).values]
    # (no builtin sum(): Abaqus CAE shadows it)
    ring_u_mean = [0.0, 0.0, 0.0]
    for u in ring_u:
        for k in range(3):
            ring_u_mean[k] += float(u[k]) / len(ring_u)
    ring_u_mag = math.sqrt(ring_u_mean[0] ** 2 + ring_u_mean[1] ** 2 + ring_u_mean[2] ** 2)
    # load-direction compliance measure: F . u_ring / |F|
    fmag = math.sqrt(FORCE[0] ** 2 + FORCE[1] ** 2 + FORCE[2] ** 2)
    ring_u_along_F = (FORCE[0] * ring_u_mean[0] + FORCE[1] * ring_u_mean[1] + FORCE[2] * ring_u_mean[2]) / fmag
    o.close()

    # Per-zone stats & mass from the tagged elements (shell_vol = sum of SHELL tets)
    shell_mass_kg = shell_vol * MATS['TI64']['rho'] * 1000.0
    zone_stats = {}
    core_mass_kg = 0.0
    worst_core_sf = 1e9
    worst_core_loc = None
    worst_core_mat = None

    for i, mat_name in enumerate(zone_of_el):
        el = el_labels[i]
        vm = core_el_vm.get(el, 0.0)
        sy = MATS[mat_name]['sy']
        sf = sy / vm if vm > 1e-6 else 999.0
        vol = el_vols[i]
        core_mass_kg += vol * MATS[mat_name]['rho'] * 1000.0
        st = zone_stats.setdefault(mat_name, dict(elems=0, vol_mm3=0.0, max_vm=0.0, min_sf=999.0, worst_xyz=None))
        st['elems'] += 1
        st['vol_mm3'] += vol
        if vm > st['max_vm']:
            st['max_vm'] = vm
        if sf < st['min_sf']:
            st['min_sf'] = sf
            st['worst_xyz'] = [round(c, 1) for c in centroids[i]]
        if sf < worst_core_sf:
            worst_core_sf = sf
            worst_core_loc = [round(c, 1) for c in centroids[i]]
            worst_core_mat = mat_name

    shell_sf = MATS['TI64']['sy'] / shell_max
    rec = dict(
        job=job_name,
        total_mass_kg=round(shell_mass_kg + core_mass_kg, 4),
        shell_mass_kg=round(shell_mass_kg, 4),
        core_mass_kg=round(core_mass_kg, 4),
        max_U_mm=round(umax, 4),
        ring_U_mm=round(ring_u_mag, 4),
        ring_U_along_F_mm=round(ring_u_along_F, 4),
        stiffness_N_per_mm=round(fmag / ring_u_along_F, 1) if ring_u_along_F > 1e-9 else None,
        core_max_U_mm=round(core_umax, 4),
        shell_vol_mm3=round(shell_vol, 1),
        core_vol_mm3=round(core_vol, 1),
        core_max_vm_MPa=round(max(core_el_vm.values()), 1) if core_el_vm else 0.0,
        shell_max_MPa=round(shell_max, 1),
        shell_p999_MPa=round(shell_p999, 1),
        shell_SF=round(shell_sf, 3),
        core_min_SF=round(worst_core_sf, 3),
        core_worst_mat=worst_core_mat,
        core_worst_xyz=worst_core_loc,
        overall_min_SF=round(min(shell_sf, worst_core_sf), 3),
        zones=dict((k, dict(elems=v['elems'], vol_mm3=round(v['vol_mm3'], 1),
                            max_vm=round(v['max_vm'], 1), min_sf=round(v['min_sf'], 3),
                            worst_xyz=v['worst_xyz'])) for k, v in zone_stats.items())
    )
    with open(job_name + '_zones.json', 'w') as fh:
        json.dump(dict(labels=el_labels, zones=zone_of_el, centroids=[[round(c, 2) for c in p] for p in centroids],
                       vm=[round(core_el_vm.get(l, 0.0), 2) for l in el_labels]), fh)
    print('=== RESULT %s ===' % job_name)
    print(json.dumps(rec, indent=2))
    return rec, core_el_vm

def log_iter(it, rec, cur_zones, cur_vm):
    counts = dict((k, 0) for k in LADDER)
    saturated = 0
    for i, mat_name in enumerate(cur_zones):
        counts[mat_name] = counts.get(mat_name, 0) + 1
        if True:
            vm = cur_vm.get(el_labels[i], 0.0)
            sf = MATS[mat_name]['sy'] / vm if vm > 1e-6 else 999.0
            if sf < TARGET_SF:
                saturated += 1
    rec['saturated'] = saturated
    rec['zone_counts'] = dict((k, v) for k, v in counts.items() if v)
    cnt_str = ' '.join('%s=%d' % (k, counts[k]) for k in LADDER if counts[k])
    print('ITER %d | %s | saturated=%d | core_min_SF=%.3f | shell_SF=%.3f | mass=%.4f kg' % (
        it, cnt_str, saturated, rec['core_min_SF'], rec['shell_SF'], rec['total_mass_kg']))
    return saturated

history = []

if os.environ.get('LATTICE_SANITY'):
    # Sanity check: core must carry load and GYR_040 vs GYR_025 must differ
    r40, _ = solve_and_eval('sanity_all_gyr040', ['GYR_040'] * len(core_elems))
    r25, _ = solve_and_eval('sanity_all_gyr025', ['GYR_025'] * len(core_elems))
    with open('sanity.json', 'w') as fh:
        json.dump([r40, r25], fh, indent=2)
    assert r40['core_max_vm_MPa'] > 0 and r40['core_max_U_mm'] > 0, 'core carries no load'
    assert abs(r40['max_U_mm'] - r25['max_U_mm']) > 1e-3, 'GYR_040 and GYR_025 give same displacement'
    print('SANITY OK')
    raise SystemExit(0)

# Iteration 0: approved domain seed. Map by element label (same STEP + seed -> same mesh as cycle 1); unmatched -> D1.
_dp = json.load(open(os.path.join(os.path.dirname(HERE), 'domain_proposal', 'domain_seed_zones.json')))
_dmap = dict(zip(_dp['labels'], _dp['domain']))
DOM = [_dmap.get(lab, 0) for lab in el_labels]
_hit = len([lab for lab in el_labels if lab in _dmap])  # abaqus import shadows built-in sum
print('Domain map: %d of %d core elements matched' % (_hit, len(el_labels)))
assert _hit >= 0.98 * len(el_labels), 'mesh differs from cycle 1: domain map covers only %d/%d' % (_hit, len(el_labels))
# Cycle 3 warm start: cycle-2 final layout (same mesh -> same labels)
_c2 = json.load(open(os.path.join(os.path.dirname(HERE), 'bracket_opt_cycle2_new', 'iter6_graded_opt_zones.json')))
_c2map = dict(zip(_c2['labels'], _c2['zones']))
_c3 = json.load(open(os.path.join(os.path.dirname(HERE), 'bracket_opt_cycle4_new', 'iter6_graded_opt_zones.json')))
_c3map = dict(zip(_c3['labels'], _c3['zones']))
zones = [str(_c3map.get(lab, 'GYR_025')) for lab in el_labels]  # cycle 4 warm-starts from cycle 3; py2 unicode -> str
for i in SKIN_ADD:
    zones[i] = 'TI64'
assert len([z for z in zones if z in MATS]) == len(zones), 'unknown material in cycle-2 zone map'
assert set(i for i, z in enumerate(zones) if z == 'TI64') == SKIN_ADD, 'Ti64 only in the thickened skin layer'
rec0, vm0 = solve_and_eval('iter0_cycle4_final_aniso', zones)  # cycle 7 starts from the same point as cycle 6
log_iter(0, rec0, zones, vm0)
history.append(rec0)

# Iterative stress-driven lattice-only density ladder optimization:
# - Core stays strictly on LADDER = ['GYR_025', 'GYR_040', 'IWP_040', 'GYR_060', 'GYR_080'] (never TI64)
# - If SF < TARGET_SF, move element UP one step (and elements within HALO_MM=2.5 mm UP by at most one step)
# - Elif SF > 2.2 * TARGET_SF and current step > 0, move DOWN one step
# - Stop when no element changes or after MAX_ITERS=6 iterations
vm_cur = vm0
for it in range(1, MAX_ITERS + 1):
    hot_set = set()
    sf_of_el = []
    for i, mat_name in enumerate(zones):
        vm = vm_cur.get(el_labels[i], 0.0)
        sf = MATS[mat_name]['sy'] / vm if vm > 1e-6 else 999.0
        sf_of_el.append(sf)
        if sf < TARGET_SF:
            hot_set.add(i)
    up_set = dilate_indices(hot_set, HALO_MM)

    # Cycle 3 rule: pick the material by predicted SF, not by 'one step denser'. Measured in cycle 2:
    # stress scales as E^ALPHA when an element changes lattice (strain-controlled under the skin):
    # ALPHA ~ 0.69 for hot elements (vm > 80 MPa), ~0.45 elsewhere.
    new_zones = []
    n_changed = 0
    for i, mat_name in enumerate(zones):
        vm = vm_cur.get(el_labels[i], 0.0)
        new_mat = mat_name
        if i in SKIN_ADD:            # thickened skin stays solid
            new_zones.append(mat_name)
            continue
        if vm > 1e-6 and (i in up_set or sf_of_el[i] > DEMOTE_MULT * TARGET_SF):
            alpha = ALPHA_HOT if vm > 80.0 else ALPHA_REST
            e0 = MATS[mat_name]['E']
            g0 = e0 * G_OVER_E[mat_name[:3]] if mat_name != 'TI64' else e0 / 2.7
            # cycle 7: shear-aware and conservative - stress follows the LARGER of the E and G stiffness ratios
            pred = dict((c, MATS[c]['sy'] / (vm * max(MATS[c]['E'] / e0, MATS[c]['E'] * G_OVER_E[c[:3]] / g0) ** alpha))
                        for c in LATTICE_MATS)
            need = TARGET_SF if i in up_set else 1.5 * TARGET_SF
            ok = [c for c in LATTICE_MATS if pred[c] >= need]
            if ok:
                new_mat = min(ok, key=lambda c: MATS[c]['rel_rho'])        # lightest that meets the need
            elif i in up_set:
                new_mat = max(LATTICE_MATS, key=lambda c: pred[c])         # best available
        if new_mat != mat_name:
            n_changed += 1
        new_zones.append(new_mat)

    if n_changed == 0:
        print('Converged after iteration %d: no core element changed' % (it - 1))
        break

    zones = new_zones
    assert set(i for i, z in enumerate(zones) if z == 'TI64') == SKIN_ADD, 'Ti64 only in the thickened skin layer'
    rec, vm_cur = solve_and_eval('iter%d_graded_opt' % it, zones)
    log_iter(it, rec, zones, vm_cur)
    history.append(rec)

# Save history and final element zone map
with open('opt_history.json', 'w') as fh:
    json.dump(history, fh, indent=2)
with open('final_zone_summary.json', 'w') as fh:
    # Save bounding boxes of each zone for Fusion CAD / explicit TPMS generation
    z_pts = {}
    for i, zname in enumerate(zones):
        z_pts.setdefault(zname, []).append(centroids[i])
    z_bbox = {}
    for k, pts in z_pts.items():
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
        z_bbox[k] = dict(count=len(pts), x=[round(min(xs),1), round(max(xs),1)],
                         y=[round(min(ys),1), round(max(ys),1)], z=[round(min(zs),1), round(max(zs),1)])
    json.dump(dict(final=history[-1], zone_bboxes=z_bbox), fh, indent=2)

mdb.saveAs(pathName=os.path.join(HERE, 'Bracket_Insert3_Opt.cae'))
print('DONE. Saved opt_history.json and Bracket_Insert3_Opt.cae')
