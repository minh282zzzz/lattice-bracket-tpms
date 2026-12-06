# -*- coding: utf-8 -*-
"""Abaqus/Viewer script for P0: compare LATTICE-1 nodal-extrapolated display (765.7 MPa)
against unaveraged Quilt (element-face) and a close-up around max-IP voxel 10114306 (496.56 MPa).
Run: C:\SIMULIA\Commands\abaqus.bat viewer noGUI=plot_ip_vs_nodal.py
"""
import os
from abaqus import *
from abaqusConstants import *
import visualization
import displayGroupOdbToolset as dgo

ODB_PATH = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond\graded_diamond_L10_h045.odb'
OUT_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond_verification_20261202\p0_odb_audit'

vp = session.viewports['Viewport: 1']
vp.setValues(width=280, height=195)
session.graphicsOptions.setValues(backgroundStyle=SOLID, backgroundColor='#FFFFFF')
vp.viewportAnnotationOptions.setValues(
    triad=ON, title=OFF, state=ON, compass=OFF,
    legendFont='-*-arial-bold-r-normal-*-*-140-*-*-p-*-*-*',
)
session.printOptions.setValues(vpDecorations=OFF, reduceColors=False)

o = session.openOdb(name=ODB_PATH, readOnly=True)
vp.setValues(displayedObject=o)
step_name = o.steps.keys()[-1]
vp.odbDisplay.setFrame(step=0, frame=len(o.steps[step_name].frames) - 1)
vp.odbDisplay.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=('LATTICE-1',)))
vp.odbDisplay.setPrimaryVariable(
    variableLabel='S',
    outputPosition=INTEGRATION_POINT,
    refinement=(INVARIANT, 'Mises'),
)
vp.odbDisplay.commonOptions.setValues(visibleEdges=FREE, deformationScaling=UNIFORM, uniformScaleFactor=1.0)
vp.odbDisplay.display.setValues(plotState=(CONTOURS_ON_DEF,))

c = (62.0, 0.0, 42.0)
vp.view.setValues(cameraTarget=c, cameraPosition=(c[0] + 400.0, c[1] - 400.0, c[2] + 320.0), cameraUpVector=(0.0, 0.0, 1.0))
vp.view.fitView()

# 1. Default nodal-extrapolated averaged contour (75% avg -> 765.7 MPa max)
vp.odbDisplay.basicOptions.setValues(averagingThreshold=75, computeOrder=EXTRAPOLATE_AVERAGE_COMPUTE)
vp.odbDisplay.contourOptions.setValues(
    contourType=BANDED, contourStyle=CONTINUOUS,
    minAutoCompute=ON, maxAutoCompute=ON,
)
session.printToFile(fileName=os.path.join(OUT_DIR, 'p0_lattice_nodal_extrap_iso'), format=PNG, canvasObjects=(vp,))

# 2. Quilt (element-based, no nodal averaging) to trace element-level values without inter-element smoothing
vp.odbDisplay.basicOptions.setValues(averageElementOutput=OFF, computeOrder=EXTRAPOLATE_COMPUTE_AVERAGE)
vp.odbDisplay.contourOptions.setValues(
    contourType=QUILT, contourStyle=CONTINUOUS,
    minAutoCompute=ON, maxAutoCompute=ON,
)
session.printToFile(fileName=os.path.join(OUT_DIR, 'p0_lattice_quilt_iso'), format=PNG, canvasObjects=(vp,))

# 3. Close-up around hotspot voxel LATTICE-1.10114306 (centroid ~ 103.92, 6.08, 67.48)
hc = (103.92, 6.08, 67.48)
vp.view.setValues(cameraTarget=hc, cameraPosition=(hc[0] + 35.0, hc[1] - 35.0, hc[2] + 25.0), cameraUpVector=(0.0, 0.0, 1.0))
vp.view.zoom(5.5)
vp.odbDisplay.commonOptions.setValues(visibleEdges=EXTERIOR)
session.printToFile(fileName=os.path.join(OUT_DIR, 'p0_hotspot_quilt_zoom'), format=PNG, canvasObjects=(vp,))

# Also switch back to nodal extrapolated on same zoom to show why 765.7 MPa appears at staircase corner
vp.odbDisplay.basicOptions.setValues(averagingThreshold=75, computeOrder=EXTRAPOLATE_AVERAGE_COMPUTE)
vp.odbDisplay.contourOptions.setValues(contourType=BANDED, contourStyle=CONTINUOUS)
session.printToFile(fileName=os.path.join(OUT_DIR, 'p0_hotspot_nodal_zoom'), format=PNG, canvasObjects=(vp,))

o.close()
print('Saved P0 Viewer comparison PNGs.')
