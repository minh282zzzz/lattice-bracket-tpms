# -*- coding: utf-8 -*-
"""Read-only geometry check of the bracket STEP (abaqus cae noGUI=check_cad_geometry.py).
Reports per body: geometry validity, edge-type counts (arc / line / spline), short edges (< SHORT mm) and their
location, small faces, and arcs whose radius differs from the design holes. Writes cycles/cycle8_real_lattice/GEOMETRY_CHECK.json.
"""
from abaqus import *
from abaqusConstants import *
from caeModules import *
import json, os

PROJECT_ROOT = os.environ.get(
    'LATTICE_PROJECT_ROOT',
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    if '__file__' in globals() else os.getcwd()
)
CAD_DIR = os.environ.get(
    'BRACKET_CAD_DIR',
    os.path.join(os.path.expanduser('~'), 'Desktop', 'Bracket_A_TopOpt_Ti64', '03_abaqus', 'fusion_match')
)
STEP = os.path.join(CAD_DIR, 'bracket_shell_and_core.step')
OUT = os.path.join(PROJECT_ROOT, 'cycles', 'cycle8_real_lattice', 'GEOMETRY_CHECK.json')
SHORT = 0.5
m = mdb.models['Model-1']
g = mdb.openStep(STEP, scaleFromFile=OFF)
rep = {}
for i in range(2):
    p = m.PartFromGeometryFile(name='B%d' % i, geometryFile=g, bodyNum=i + 1, scale=10.0, combine=False,
                               dimensionality=THREE_D, type=DEFORMABLE_BODY)
    kinds, short, radii = {}, [], {}
    for e in p.edges:
        L = e.getSize(printResults=False)
        try:
            r = e.getRadius()
            k = 'arc'
            radii[round(r, 2)] = radii.get(round(r, 2), 0) + 1
        except Exception:
            k = 'line_or_spline'
        kinds[k] = kinds.get(k, 0) + 1
        if L < SHORT:
            short.append(dict(len_mm=round(L, 4), kind=k, at=[round(c, 2) for c in e.pointOn[0]]))
    small_faces = []
    for f in p.faces:
        a = f.getSize(printResults=False)
        if a < 0.5:
            small_faces.append(dict(area_mm2=round(a, 4), at=[round(c, 2) for c in f.pointOn[0]]))
    try:
        chk = str(p.checkGeometry(level=20))
    except Exception as ex:
        chk = 'checkGeometry failed: %s' % ex
    bb = p.cells.getBoundingBox() if len(p.cells) else p.vertices.getBoundingBox()
    rep[p.name] = dict(cells=len(p.cells), faces=len(p.faces), edges=len(p.edges), vertices=len(p.vertices),
                       edge_kinds=kinds, short_edges=len(short), short_edge_list=sorted(short, key=lambda d: d['len_mm'])[:200],
                       small_faces=len(small_faces), small_face_list=small_faces[:100],
                       arc_radii_count=dict((str(k), v) for k, v in sorted(radii.items())),
                       bbox=[list(bb['low']), list(bb['high'])], check=chk)
    print('%s: cells %d faces %d edges %d | %s | short edges (<%.1f mm) %d | small faces %d' % (
        p.name, len(p.cells), len(p.faces), len(p.edges), kinds, SHORT, len(short), len(small_faces)))
json.dump(rep, open(OUT, 'w'), indent=1)
print('written', OUT)
