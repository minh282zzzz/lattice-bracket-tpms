# -*- coding: utf-8 -*-
"""Abaqus CAE Viewer script (abaqus cae noGUI=plot_graded_diamond.py) generating split-part
white-background PNGs of graded_diamond_L10_h045.odb:
  - graded_diamond_mises_whole_iso.png (SKIN-1 + LATTICE-1)
  - graded_diamond_mises_skin_iso.png  (SKIN-1 alone)
  - graded_diamond_mises_lattice_iso.png (LATTICE-1 alone)
  - graded_diamond_mises_lattice_side.png (LATTICE-1 side view showing grading)
  - graded_diamond_mesh_iso.png (undeformed split mesh)
"""
from abaqus import *
from abaqusConstants import *
from caeModules import *
import json
import os
import displayGroupOdbToolset as dgo

OUT_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond'
ODB_PATH = os.path.join(OUT_DIR, 'graded_diamond_L10_h045.odb')
RES_PATH = os.path.join(OUT_DIR, 'graded_diamond_results.json')
FIG_DIR = os.path.join(OUT_DIR, 'figures')
if not os.path.exists(FIG_DIR):
    os.makedirs(FIG_DIR)

vp = session.viewports['Viewport: 1']
vp.setValues(width=280, height=195)
session.graphicsOptions.setValues(backgroundStyle=SOLID, backgroundColor='#FFFFFF')
vp.viewportAnnotationOptions.setValues(
    triad=ON, title=OFF, state=OFF, compass=OFF,
    legendFont='-*-arial-bold-r-normal-*-*-140-*-*-p-*-*-*',
)
session.printOptions.setValues(vpDecorations=OFF, reduceColors=False)


def camera(view):
    c = (62.0, 0.0, 42.0)
    d = {'iso': ((1.0, -1.0, 0.8), (0, 0, 1)), 'side': ((0.0, 1.0, 0.0), (0, 0, 1))}[view]
    vp.view.setValues(
        cameraTarget=c,
        cameraPosition=tuple(c[i] + 400.0 * d[0][i] for i in range(3)),
        cameraUpVector=d[1],
    )
    vp.view.fitView()


def shot(name):
    session.printToFile(fileName=os.path.join(FIG_DIR, name), format=PNG, canvasObjects=(vp,))


r = json.load(open(RES_PATH, 'r')) if os.path.exists(RES_PATH) else None
skin_cap = r['skin']['p999_vm'] if r else 450.0
lat_cap = r['lattice']['p999_vm'] if r else 520.0

o = session.openOdb(name=ODB_PATH, readOnly=True)
vp.setValues(displayedObject=o)
vp.odbDisplay.setPrimaryVariable(variableLabel='S', outputPosition=INTEGRATION_POINT, refinement=(INVARIANT, 'Mises'))
vp.odbDisplay.commonOptions.setValues(visibleEdges=FREE)

for what, inst, cap in (
    ('whole', None, skin_cap),
    ('skin', 'SKIN-1', skin_cap),
    ('lattice', 'LATTICE-1', lat_cap),
):
    if inst:
        vp.odbDisplay.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=(inst,)))
    else:
        vp.odbDisplay.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=('SKIN-1', 'LATTICE-1')))
    vp.odbDisplay.contourOptions.setValues(
        maxAutoCompute=OFF, maxValue=float(cap), minAutoCompute=OFF, minValue=0.0, contourStyle=CONTINUOUS,
    )
    vp.odbDisplay.display.setValues(plotState=(CONTOURS_ON_DEF,))
    camera('iso')
    shot('graded_diamond_mises_%s_iso' % what)
    if what == 'lattice':
        camera('side')
        shot('graded_diamond_mises_lattice_side')

vp.odbDisplay.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=('SKIN-1', 'LATTICE-1')))
vp.odbDisplay.display.setValues(plotState=(UNDEFORMED,))
vp.odbDisplay.commonOptions.setValues(visibleEdges=ALL)
camera('iso')
shot('graded_diamond_mesh_iso')
o.close()
print('Saved Viewer PNGs in', FIG_DIR)
