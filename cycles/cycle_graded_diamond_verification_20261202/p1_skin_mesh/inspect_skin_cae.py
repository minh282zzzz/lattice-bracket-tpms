# -*- coding: utf-8 -*-
"""Inspect problematic elements in skin_mesh_clean/skin_geometry.cae & skin_mesh.inp:
- Create diagnostic element sets WORST_SHAPE (47526) & BAD_VERTEX_J (10 neg vertex detJ elems)
- Render before-repair close-up PNG in Abaqus CAE Viewer
- Report adjacent CAD edges/radii near each bad centroid.
Run: C:\SIMULIA\Commands\abaqus.bat cae noGUI=inspect_skin_cae.py
"""
import json, os, re
from abaqus import *
from abaqusConstants import *
from caeModules import *

OUT_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond_verification_20261202\p1_skin_mesh'
CAE_PATH = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond\skin_mesh_clean\skin_geometry.cae'
DIAG_JSON = os.path.join(OUT_DIR, 'baseline_bad_elems_detail.json')

openMdb(pathName=CAE_PATH)
m = mdb.models['Model-1']
br = m.parts['SKIN']

bad_list = json.load(open(DIAG_JSON, 'r'))
print('Loaded %d diagnostic elements; SKIN part faces=%d edges=%d cells=%d' % (
    len(bad_list), len(br.faces), len(br.edges), len(br.cells)))

# Find nearby CAD edges (radius & size) within 3.0 mm of each unique y>=0 bad centroid
near_info = []
for item in bad_list[:6]:
    cx, cy, cz = item['centroid_mm']
    hits = []
    for e in br.edges:
        try:
            pt = e.pointOn[0]
            d = ((pt[0]-cx)**2 + (pt[1]-cy)**2 + (pt[2]-cz)**2) ** 0.5
            if d <= 4.0:
                sz = float(e.getSize(printResults=False))
                try:
                    rad = round(float(e.getRadius()), 3)
                except Exception:
                    rad = None
                hits.append({'edge_idx': int(e.index), 'dist': round(d, 2), 'len': round(sz, 3), 'radius': rad, 'pt': [round(float(x), 2) for x in pt]})
        except Exception:
            pass
    hits.sort(key=lambda r: r['dist'])
    near_info.append({'elem': item['elem'], 'centroid': item['centroid_mm'], 'nearby_edges': hits[:8]})

json.dump(near_info, open(os.path.join(OUT_DIR, 'cae_nearby_edges_diag.json'), 'w'), indent=2)

# Render ODB view highlighting SKIN-1.47526 and BAD_VERTEX_J on graded_diamond_L10_h045.odb
ODB_PATH = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond\graded_diamond_L10_h045.odb'
o = session.openOdb(name=ODB_PATH, readOnly=True)
vp = session.viewports['Viewport: 1']
vp.setValues(displayedObject=o, width=280, height=195)
session.graphicsOptions.setValues(backgroundStyle=SOLID, backgroundColor='#FFFFFF')
vp.viewportAnnotationOptions.setValues(triad=ON, title=OFF, state=OFF, compass=OFF)
session.printOptions.setValues(vpDecorations=OFF, reduceColors=False)
import displayGroupOdbToolset as dgo
vp.odbDisplay.displayGroup.replace(leaf=dgo.LeafFromElementLabels(partInstanceName='SKIN-1', elementLabels=('47526', '50008', '59209', '63392', '63869', '87496')))
vp.odbDisplay.display.setValues(plotState=(UNDEFORMED,))
vp.odbDisplay.commonOptions.setValues(visibleEdges=ALL, fillColor='#DC2626')
c = (62.0, 0.0, 42.0)
vp.view.setValues(cameraTarget=c, cameraPosition=(c[0] + 350.0, c[1] - 350.0, c[2] + 280.0), cameraUpVector=(0, 0, 1))
vp.view.fitView()
session.printToFile(fileName=os.path.join(OUT_DIR, 'p1_baseline_bad_elems_loc'), format=PNG, canvasObjects=(vp,))
o.close()
print('Saved cae_nearby_edges_diag.json & p1_baseline_bad_elems_loc.png')
