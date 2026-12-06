# -*- coding: utf-8 -*-
"""Abaqus/Viewer 2022 script: opens graded_diamond_L10_h045.odb read-only at
Increment 1 (Step Time = 1.000) showing S, Mises on the internal LATTICE-1
through a translucent SKIN-1 outer shell using independent Overlay Plot layers.

Usage (interactive GUI):
    abaqus viewer script=view_skin_and_lattice.py
"""
import os
from abaqus import *
from abaqusConstants import *
import visualization
import displayGroupOdbToolset as dgo

BASE_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond'
ODB_PATH = os.path.join(BASE_DIR, 'graded_diamond_L10_h045.odb')
export_png = os.environ.get('ABAQUS_EXPORT_PREVIEW_PNG', '').strip()

vp = session.viewports['Viewport: 1']
if export_png:
    vp.setValues(width=280, height=195)

o = session.openOdb(name=ODB_PATH, readOnly=True)
vp.setValues(displayedObject=o)

# Named Display Groups for quick manual toggling in the Results tree
session.DisplayGroup(
    name='SKIN_ONLY',
    leaf=dgo.LeafFromPartInstance(partInstanceName=('SKIN-1',)),
)
session.DisplayGroup(
    name='LATTICE_ONLY',
    leaf=dgo.LeafFromPartInstance(partInstanceName=('LATTICE-1',)),
)
session.DisplayGroup(
    name='SKIN_AND_LATTICE',
    leaf=dgo.LeafFromPartInstance(partInstanceName=('SKIN-1', 'LATTICE-1')),
)

step_name = o.steps.keys()[-1]
last_frame_idx = len(o.steps[step_name].frames) - 1

# Set the isometric camera in SINGLE mode on the full assembly BEFORE creating layers
vp.odbDisplay.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=('SKIN-1', 'LATTICE-1')))
vp.odbDisplay.setFrame(step=0, frame=last_frame_idx)
vp.odbDisplay.commonOptions.setValues(
    deformationScaling=UNIFORM,
    uniformScaleFactor=1.0,
)
vp.odbDisplay.display.setValues(plotState=(DEFORMED,))
target = (62.0, 0.0, 42.0)
vp.view.setValues(
    cameraTarget=target,
    cameraPosition=(target[0] + 400.0, target[1] - 400.0, target[2] + 320.0),
    cameraUpVector=(0.0, 0.0, 1.0),
)
vp.view.fitView()

# Pre-configure Y-Plane = 0.0 view cut (inactive by default; tick in View Cut Manager to slice)
if 'Y-Plane' in vp.odbDisplay.viewCuts.keys():
    vp.odbDisplay.viewCuts['Y-Plane'].setValues(position=0.0)

# Create two overlay layers copying the fitted full-model view and decouple per-layer state/options
layer_lat = vp.Layer(name='Lattice', copyViewName='Viewport: 1')
layer_skin = vp.Layer(name='Skin_Ghost', copyViewName='Viewport: 1')

vp.setValues(
    displayMode=OVERLAY,
    visibleLayers=('Lattice', 'Skin_Ghost'),
    currentLayer='Lattice',
    viewManipLayers=ALL,
    plotOptionsLayers=CURRENT,
    plotStateLayers=CURRENT,
    fieldOutputLayers=CURRENT,
)

# Layer 1: Internal LATTICE-1 — opaque S, Mises stress contour
vp.setValues(currentLayer='Lattice')
d_lat = vp.odbDisplay
d_lat.setFrame(step=0, frame=last_frame_idx)
d_lat.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=('LATTICE-1',)))
d_lat.setPrimaryVariable(
    variableLabel='S',
    outputPosition=INTEGRATION_POINT,
    refinement=(INVARIANT, 'Mises'),
)
d_lat.commonOptions.setValues(
    deformationScaling=UNIFORM,
    uniformScaleFactor=1.0,
    visibleEdges=FREE,
    translucency=OFF,
)
d_lat.contourOptions.setValues(
    contourStyle=CONTINUOUS,
    minAutoCompute=ON,
    maxAutoCompute=ON,
)
d_lat.display.setValues(plotState=(CONTOURS_ON_DEF,))

# Layer 2: Outer SKIN-1 — translucent glass shell with feature edges only
vp.setValues(currentLayer='Skin_Ghost')
d_skin = vp.odbDisplay
d_skin.setFrame(step=0, frame=last_frame_idx)
d_skin.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=('SKIN-1',)))
d_skin.commonOptions.setValues(
    deformationScaling=UNIFORM,
    uniformScaleFactor=1.0,
    renderStyle=SHADED,
    visibleEdges=FEATURE,
    fillColor='#D0D7DE',
    edgeColorFillShade='#64748B',
    translucency=ON,
    translucencyFactor=0.22,
)
d_skin.display.setValues(plotState=(DEFORMED,))

# Set active layer back to Lattice so the S, Mises contour legend is displayed
vp.setValues(
    currentLayer='Lattice',
    visibleLayers=('Lattice', 'Skin_Ghost'),
    viewManipLayers=ALL,
)

if export_png:
    session.graphicsOptions.setValues(backgroundStyle=SOLID, backgroundColor='#FFFFFF')
    vp.viewportAnnotationOptions.setValues(
        triad=ON,
        title=OFF,
        state=ON,
        compass=OFF,
        legendFont='-*-arial-bold-r-normal-*-*-140-*-*-p-*-*-*',
    )
    session.printOptions.setValues(vpDecorations=OFF, reduceColors=False)
    out_dir = os.path.dirname(export_png)
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir)
    base_no_ext = os.path.splitext(export_png)[0]
    session.printToFile(fileName=base_no_ext, format=PNG, canvasObjects=(vp,))
    o.close()
    print('Saved overlay preview PNG:', export_png)
