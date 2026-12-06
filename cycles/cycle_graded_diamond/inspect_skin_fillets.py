# -*- coding: utf-8 -*-
"""Read-only Abaqus CAE diagnostic on the hollow SKIN solid:
1. Performs in-memory Boolean cut (FILLED - CAVITY -> SKIN). Does NOT save CAE/INP/ODB.
2. Separates the 16 single-radius R0.25 side-wall rounds caught by build_skin_mesh.py from any
   remaining small-radius arcs (R <= 0.5 mm), short edges (< 0.5 mm), and small faces (< 1.0 mm^2),
   especially on the upper arm face and inner cavity corners.
3. Measures exact Euclidean distance from each of the 48 half-skin poor tets (poor_tets_xyz.json)
   to the nearest arc/short-edge/small-face feature.

Run: abaqus cae noGUI=inspect_skin_fillets.py
"""
from abaqus import *
from abaqusConstants import *
from caeModules import *
import json
import math
import os

STEP = r'C:\Users\ASUS\Desktop\Bracket_A_TopOpt_Ti64\03_abaqus\fusion_match\bracket_shell_and_core.step'
POOR_JSON = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle8_real_lattice\skin_mesh_part\poor_tets_xyz.json'
OUT_JSON = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond\skin_fillet_diagnostic.json'

if not os.path.exists(os.path.dirname(OUT_JSON)):
    os.makedirs(os.path.dirname(OUT_JSON))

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
skin = m.parts['SKIN']

# Identify single-radius R <= 0.30 mm faces (caught by build_skin_mesh.py SKIN_DEFILLET_R=0.3)
defillet_face_ids = set()
defillet_edge_ids = set()
defillet_faces_info = []
for f in skin.faces:
    rr = set()
    lines = []
    arcs = []
    for ei in f.getEdges():
        e = skin.edges[ei]
        try:
            rr.add(round(e.getRadius(), 3))
            arcs.append(ei)
        except Exception:
            lines.append(ei)
    if len(rr) == 1 and list(rr)[0] <= 0.30:
        defillet_face_ids.add(f.index)
        for li in lines:
            defillet_edge_ids.add(li)
        pt = [round(c, 3) for c in f.pointOn[0]]
        defillet_faces_info.append({
            'face_index': int(f.index),
            'area_mm2': round(float(f.getSize(printResults=False)), 4),
            'radius_mm': float(list(rr)[0]),
            'point_on': pt,
            'line_count': len(lines),
            'arc_count': len(arcs),
        })

# Inspect ALL edges on the hollow SKIN solid
all_small_arcs = []
all_short_edges = []
edge_meta = {}
for e in skin.edges:
    length = float(e.getSize(printResults=False))
    pt = [round(float(c), 3) for c in e.pointOn[0]]
    v_ids = e.getVertices()
    v_pts = [[round(float(c), 3) for c in skin.vertices[vi].pointOn[0]] for vi in v_ids]
    rad = None
    try:
        rad = round(float(e.getRadius()), 4)
    except Exception:
        rad = None
    adj_faces = [int(fi) for fi in e.getFaces()]
    in_defillet_face = any(fi in defillet_face_ids for fi in adj_faces)
    meta = {
        'edge_index': int(e.index),
        'length_mm': round(length, 4),
        'radius_mm': rad,
        'point_on': pt,
        'vertices': v_pts,
        'adj_faces': adj_faces,
        'in_defillet_r03_face': in_defillet_face,
        'ignored_by_defillet_loop': int(e.index) in defillet_edge_ids,
    }
    edge_meta[int(e.index)] = meta
    if rad is not None and rad <= 0.60:
        all_small_arcs.append(meta)
    if length < 0.60:
        all_short_edges.append(meta)

# Inspect small faces (< 2.0 mm^2) on the hollow SKIN solid
small_faces = []
for f in skin.faces:
    area = float(f.getSize(printResults=False))
    if area < 2.0:
        pt = [round(float(c), 3) for c in f.pointOn[0]]
        e_radii = []
        e_lens = []
        for ei in f.getEdges():
            em = edge_meta[int(ei)]
            e_lens.append(em['length_mm'])
            if em['radius_mm'] is not None:
                e_radii.append(em['radius_mm'])
        small_faces.append({
            'face_index': int(f.index),
            'area_mm2': round(area, 4),
            'point_on': pt,
            'in_defillet_r03_face': int(f.index) in defillet_face_ids,
            'edge_lengths': sorted(e_lens),
            'edge_radii': sorted(list(set(e_radii))),
        })

# Match the 48 poor tets against ALL skin edges & small faces
poor_tets = json.load(open(POOR_JSON, 'r'))
def dist3(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)

# Also sample points along every edge via vertices + pointOn for proximity matching
poor_matches = []
zone_counts = {'outer_y_ge_18': 0, 'inner_y_3_to_8': 0, 'other': 0}
for idx, xyz in enumerate(poor_tets):
    yabs = abs(xyz[1])
    if yabs >= 18.0:
        zone = 'outer_y_ge_18'
    elif 2.5 <= yabs <= 9.0:
        zone = 'inner_y_3_to_8'
    else:
        zone = 'other'
    zone_counts[zone] += 1

    best_edge = None
    best_edist = 1e9
    for em in edge_meta.values():
        pts = [em['point_on']] + em['vertices']
        for p in pts:
            d = dist3(xyz, p)
            if d < best_edist:
                best_edist = d
                best_edge = em

    best_arc = None
    best_adist = 1e9
    for am in all_small_arcs:
        pts = [am['point_on']] + am['vertices']
        for p in pts:
            d = dist3(xyz, p)
            if d < best_adist:
                best_adist = d
                best_arc = am

    best_face = None
    best_fdist = 1e9
    for sf in small_faces:
        d = dist3(xyz, sf['point_on'])
        if d < best_fdist:
            best_fdist = d
            best_face = sf

    poor_matches.append({
        'index': idx,
        'xyz': xyz,
        'zone': zone,
        'nearest_edge': {
            'edge_index': best_edge['edge_index'],
            'dist_mm': round(best_edist, 3),
            'length_mm': best_edge['length_mm'],
            'radius_mm': best_edge['radius_mm'],
            'point_on': best_edge['point_on'],
            'in_defillet_r03_face': best_edge['in_defillet_r03_face'],
        },
        'nearest_small_arc_dist_mm': round(best_adist, 3) if best_arc else None,
        'nearest_small_arc_pt': best_arc['point_on'] if best_arc else None,
        'nearest_small_face_dist_mm': round(best_fdist, 3) if best_face else None,
        'nearest_small_face_area': best_face['area_mm2'] if best_face else None,
        'nearest_small_face_pt': best_face['point_on'] if best_face else None,
    })

report = {
    'skin_volume_mm3': round(float(skin.getVolume()), 3),
    'skin_counts': {'cells': len(skin.cells), 'faces': len(skin.faces), 'edges': len(skin.edges), 'vertices': len(skin.vertices)},
    'defillet_r03_faces_count': len(defillet_faces_info),
    'defillet_r03_faces': defillet_faces_info,
    'defillet_ignored_lines_count': len(defillet_edge_ids),
    'small_arcs_r_le_06_count': len(all_small_arcs),
    'small_arcs_outside_defillet_faces': [a for a in all_small_arcs if not a['in_defillet_r03_face']],
    'short_edges_lt_06_count': len(all_short_edges),
    'short_edges_lt_06': all_short_edges,
    'small_faces_lt_2mm2_count': len(small_faces),
    'small_faces_lt_2mm2': sorted(small_faces, key=lambda d: d['area_mm2']),
    'poor_tets_count': len(poor_tets),
    'poor_tets_zone_counts': zone_counts,
    'poor_tets_matches': poor_matches,
}

with open(OUT_JSON, 'w') as fp:
    json.dump(report, fp, indent=2)
print('WROTE', OUT_JSON)
print('SKIN faces/edges:', len(skin.faces), len(skin.edges),
      '| defillet R<=0.30 faces:', len(defillet_faces_info),
      '| small arcs outside those faces:', len(report['small_arcs_outside_defillet_faces']),
      '| short edges <0.6mm:', len(all_short_edges),
      '| small faces <2mm2:', len(small_faces))
print('Poor tets zones:', zone_counts)
