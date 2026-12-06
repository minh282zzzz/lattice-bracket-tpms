# -*- coding: utf-8 -*-
"""Core-only iso view and plane slices through the graded hotspot. ODBs are read only; nothing is solved.
Element colour = max von Mises over its integration points (the value used in RESULTS.md), no nodal extrapolation.
Grey = above 588.35 MPa (SF 1.5).
Run from a scratch folder:  abaqus viewer noGUI=D:\\Claude\\figs_lattice_cut\\render_lattice_slices.py
"""
from abaqus import *
from abaqusConstants import *
import numpy as np
import visualization
import displayGroupOdbToolset as dgo

T1 = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle10_plan\global'   # C10 copy of render_lattice_slices.py
OUT = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle10_plan\figs_raw'
LIMIT = 882.528 / 1.5
# job, short tag, lattice integration-point maximum already reported for it
JOBS = (('c10_graded_L12_b27', 'c10', 506.17),)
HOT = {'X-Plane': 104.825, 'Y-Plane': 1.575, 'Z-Plane': 63.876}
# plane -> (camera direction from the target, up vector)
LOOK = {'X-Plane': ((1, 0, 0), (0, 0, 1)), 'Y-Plane': ((0, -1, 0), (0, 0, 1)), 'Z-Plane': ((0, 0, 1), (0, 1, 0))}

import os
if not os.path.exists(OUT):
    os.makedirs(OUT)

session.graphicsOptions.setValues(backgroundStyle=SOLID, backgroundColor='#FFFFFF')
vp = session.viewports['Viewport: 1']
vp.makeCurrent()
vp.setValues(origin=(0, 0), width=330, height=200)
vp.viewportAnnotationOptions.setValues(
    triad=ON, legend=ON, title=OFF, state=OFF, compass=OFF, legendBox=OFF, legendMinMax=ON,
    legendPosition=(1, 98), legendTextColor='#000000', triadColor='#000000',
    legendFont='-*-arial-bold-r-normal-*-*-120-*-*-p-*-*-*')
session.printOptions.setValues(vpDecorations=OFF, reduceColors=False)
session.pngOptions.setValues(imageSize=(2200, 1333))


def look(direction, up):
    target = (62.0, 0.0, 40.0)
    pos = tuple(target[i] + 450.0 * direction[i] for i in range(3))
    vp.view.setValues(cameraPosition=pos, cameraTarget=target, cameraUpVector=up)
    vp.view.fitView()
    vp.view.zoom(zoomFactor=0.75)
    vp.view.pan(xFraction=0.09, yFraction=0.0)


def look_slice(plane, xyz, conn):
    """Frame only the elements the plane crosses; the left quarter of the image is left for the legend."""
    axis = 'XYZ'.index(plane[0])
    along = xyz[conn, axis]
    pts = xyz[conn[(along.min(1) <= HOT[plane]) & (along.max(1) >= HOT[plane])].ravel()]
    lo, hi = pts.min(0), pts.max(0)
    direction, up = LOOK[plane]
    target = 0.5 * (lo + hi)
    target[axis] = HOT[plane]
    right = np.cross(up, direction)
    du = float(np.dot(np.abs(right), hi - lo))
    dv = float(np.dot(np.abs(up), hi - lo))
    width = max(du / 0.70, dv / 0.84 * 1.65)
    pos = tuple(float(target[i] + 450.0 * direction[i]) for i in range(3))
    vp.view.setValues(cameraPosition=pos, cameraTarget=tuple(float(v) for v in target), cameraUpVector=up)
    vp.view.setValues(width=width, height=width / 1.65, viewOffsetX=0.0, viewOffsetY=0.0)
    vp.view.pan(xFraction=0.12, yFraction=0.0)


def snap(name):
    session.printToFile(fileName=os.path.join(OUT, name), format=PNG, canvasObjects=(vp,))
    print('wrote ' + name)


for job, tag, expected in JOBS:
    odb = session.openOdb(name=os.path.join(T1, job + '.odb'), readOnly=True)
    inst = odb.rootAssembly.instances['LATTICE-1']
    stress = odb.steps['Load'].frames[-1].fieldOutputs['S'].getSubset(region=inst, position=INTEGRATION_POINT)
    labels = np.concatenate([np.asarray(b.elementLabels) for b in stress.bulkDataBlocks])
    mises = np.concatenate([np.asarray(b.mises).ravel() for b in stress.bulkDataBlocks])
    assert labels.size == mises.size
    uniq, back = np.unique(labels, return_inverse=True)
    peak = np.zeros(uniq.size)
    np.maximum.at(peak, back, mises)
    print('%s: %d elements, max %.2f MPa, above limit %d' % (tag, uniq.size, peak.max(), (peak > LIMIT).sum()))
    assert abs(peak.max() - expected) < 0.05, 'maximum differs from the reported value'

    xyz = np.array([n.coordinates for n in inst.nodes], dtype=float)
    index = dict((n.label, i) for i, n in enumerate(inst.nodes))
    conn = np.array([[index[v] for v in e.connectivity] for e in inst.elements])

    scratch = session.ScratchOdb(odb)
    step = scratch.Step(name='Session Step', description='element max', domain=TIME, timePeriod=1.0)
    frame = step.Frame(incrementNumber=0, frameValue=0.0, description='element max')
    field = frame.FieldOutput(name='SMAX', description='von Mises, max over integration points', type=SCALAR)
    field.addData(position=WHOLE_ELEMENT, instance=inst, labels=tuple(int(v) for v in uniq),
                  data=tuple((float(v),) for v in peak))

    vp.setValues(displayedObject=odb)
    od = vp.odbDisplay
    od.setFrame(step='Session Step', frame=0)
    od.setPrimaryVariable(variableLabel='SMAX', outputPosition=WHOLE_ELEMENT)
    od.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=('LATTICE-1',)))
    od.display.setValues(plotState=(CONTOURS_ON_UNDEF,))
    od.commonOptions.setValues(visibleEdges=NONE)
    od.contourOptions.setValues(contourType=QUILT, maxAutoCompute=OFF, maxValue=LIMIT, minAutoCompute=OFF,
                                minValue=0.0, showMaxLocation=ON, spectrum='Rainbow')

    od.setValues(viewCut=OFF)
    n = 3.0 ** -0.5
    look((n * 1.2, -n * 1.2, n), (0, 0, 1))
    snap(tag + '_iso')

    for plane in ('X-Plane', 'Y-Plane', 'Z-Plane'):
        od.viewCuts[plane].setValues(position=HOT[plane], showModelAboveCut=False, showModelBelowCut=False,
                                     showModelOnCut=True)
        od.setValues(viewCutNames=(plane,), viewCut=ON)
        look_slice(plane, xyz, conn)
        snap('%s_slice_%s' % (tag, plane[0]))
    odb.close()
print('DONE')
