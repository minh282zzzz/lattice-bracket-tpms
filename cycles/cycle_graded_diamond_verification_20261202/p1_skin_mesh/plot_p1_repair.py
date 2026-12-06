# -*- coding: utf-8 -*-
"""Render close-up comparison of skin_mesh_clean (with SKIN-1.47526 highlighted) vs
skin_v2_compact at the inner pocket shoulder (103.8, 17.6, 28.8).
Run: C:\SIMULIA\Commands\abaqus.bat viewer noGUI=plot_p1_repair.py
"""
import os
from abaqus import *
from abaqusConstants import *
import visualization
import displayGroupOdbToolset as dgo

OUT_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond_verification_20261202\p1_skin_mesh'
ODB_CLEAN = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond\graded_diamond_L10_h045.odb'
ODB_V2_DC = os.path.join(OUT_DIR, 'skin_v2_compact', 'skin_v2_dc.odb')

vp = session.viewports['Viewport: 1']
vp.setValues(width=280, height=195)
session.graphicsOptions.setValues(backgroundStyle=SOLID, backgroundColor='#FFFFFF')
vp.viewportAnnotationOptions.setValues(triad=ON, title=OFF, state=OFF, compass=OFF)
session.printOptions.setValues(vpDecorations=OFF, reduceColors=False)

# 1. Baseline skin_mesh_clean zoomed at (103.8, 17.6, 28.8)
o1 = session.openOdb(name=ODB_CLEAN, readOnly=True)
vp.setValues(displayedObject=o1)
vp.odbDisplay.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=('SKIN-1',)))
vp.odbDisplay.display.setValues(plotState=(UNDEFORMED,))
vp.odbDisplay.commonOptions.setValues(visibleEdges=ALL, renderStyle=SHADED, fillColor='#CBD5E1')
tgt = (103.83, 17.58, 28.79)
vp.view.setValues(cameraTarget=tgt, cameraPosition=(tgt[0] + 15.0, tgt[1] + 20.0, tgt[2] + 10.0), cameraUpVector=(0, 0, 1))
vp.view.zoom(9.0)
session.printToFile(fileName=os.path.join(OUT_DIR, 'p1_skin_clean_pocket_zoom'), format=PNG, canvasObjects=(vp,))
o1.close()

# 2. Repaired skin_v2_compact zoomed at same target (103.8, 17.6, 28.8)
o2 = session.openOdb(name=ODB_V2_DC, readOnly=True)
vp.setValues(displayedObject=o2)
vp.odbDisplay.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=('SKIN-1',)))
vp.odbDisplay.display.setValues(plotState=(UNDEFORMED,))
vp.odbDisplay.commonOptions.setValues(visibleEdges=ALL, renderStyle=SHADED, fillColor='#99F6E4')
vp.view.setValues(cameraTarget=tgt, cameraPosition=(tgt[0] + 15.0, tgt[1] + 20.0, tgt[2] + 10.0), cameraUpVector=(0, 0, 1))
vp.view.zoom(9.0)
session.printToFile(fileName=os.path.join(OUT_DIR, 'p1_skin_v2_pocket_zoom'), format=PNG, canvasObjects=(vp,))
o2.close()
print('Saved P1 before/after close-up PNGs.')
