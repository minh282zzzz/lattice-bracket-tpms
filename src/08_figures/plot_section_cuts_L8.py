# -*- coding: utf-8 -*-
"""Cycle-8 half-cut (y = 0) shear-stress pictures (abaqus cae noGUI=plot_section_cuts_L8.py; env C8_TAGS='_test').
Per job: view cut at y = 0 keeping y <= 0, looked at from +y onto the cut face, Z up, no mesh lines:
  S13 (shear in the x-z plane, the bending shear of this load), Tresca (= 2 x max shear),
  for the whole part and for the lattice alone. Symmetric colour range for S13 (+-p99 of |S13|).
"""
from abaqus import *
from abaqusConstants import *
from caeModules import *
import os
import numpy as np
import displayGroupOdbToolset as dgo

PROJECT_ROOT = os.environ.get(
    'LATTICE_PROJECT_ROOT',
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    if '__file__' in globals() else os.getcwd()
)
ROOT = os.path.join(PROJECT_ROOT, 'cycles', 'cycle8_real_lattice')
OUT = os.path.join(ROOT, 'figures_cut')
if not os.path.exists(OUT):
    os.makedirs(OUT)
TAGS = os.environ.get('C8_TAGS', '_test').split(',')
vp = session.viewports['Viewport: 1']
vp.setValues(width=300, height=170)
session.graphicsOptions.setValues(backgroundStyle=SOLID, backgroundColor='#FFFFFF')
vp.viewportAnnotationOptions.setValues(triad=ON, title=OFF, state=OFF, compass=OFF,
                                       legendFont='-*-arial-bold-r-normal-*-*-140-*-*-p-*-*-*')
session.printOptions.setValues(vpDecorations=OFF, reduceColors=False)


def view_cut_face():
    c = (62.0, 0.0, 42.0)
    vp.view.setValues(cameraTarget=c, cameraPosition=(c[0], 400.0, c[2]), cameraUpVector=(0, 0, 1))
    vp.view.fitView()


def p99_abs(o, inst, comp):
    f = o.steps['Load'].frames[-1].fieldOutputs['S'].getSubset(region=o.rootAssembly.instances[inst])
    v = np.array([x.data[comp] for x in f.values])
    return float(np.percentile(np.abs(v), 99.0))


for tag in TAGS:
    for t in ('gyroid', 'diamond', 'iwp', 'schwarzp'):
        odbp = os.path.join(ROOT, t + tag, 'c8_%s.odb' % t)
        if not os.path.exists(odbp):
            continue
        o = session.openOdb(name=odbp, readOnly=True)
        vp.setValues(displayedObject=o)
        od = vp.odbDisplay
        od.commonOptions.setValues(visibleEdges=FREE)
        od.display.setValues(plotState=(CONTOURS_ON_UNDEF,))
        od.viewCuts['Y-Plane'].setValues(position=0.0, showModelAboveCut=False, showModelBelowCut=True,
                                         showModelOnCut=True)
        od.setValues(viewCutNames=('Y-Plane',), viewCut=ON)
        caps = {}
        for inst in ('SKIN-1', 'LATTICE-1'):
            caps[inst] = p99_abs(o, inst, 4)          # S13 is component index 4 (S11 S22 S33 S12 S13 S23)
        for what, insts in (('whole', ('SKIN-1', 'LATTICE-1')), ('lattice', ('LATTICE-1',))):
            od.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=insts))
            cap = max(caps[i] for i in insts) if what == 'lattice' else caps['SKIN-1']
            od.setPrimaryVariable(variableLabel='S', outputPosition=INTEGRATION_POINT, refinement=(COMPONENT, 'S13'))
            od.contourOptions.setValues(contourStyle=CONTINUOUS, maxAutoCompute=OFF, maxValue=cap,
                                        minAutoCompute=OFF, minValue=-cap, spectrum='Rainbow')
            view_cut_face()
            session.printToFile(fileName=os.path.join(OUT, 'c8%s_%s_cutY0_S13_%s' % (tag, t, what)), format=PNG,
                                canvasObjects=(vp,))
            od.setPrimaryVariable(variableLabel='S', outputPosition=INTEGRATION_POINT, refinement=(INVARIANT, 'Tresca'))
            od.contourOptions.setValues(maxAutoCompute=OFF, maxValue=2.2 * cap, minAutoCompute=OFF, minValue=0.0)
            session.printToFile(fileName=os.path.join(OUT, 'c8%s_%s_cutY0_Tresca_%s' % (tag, t, what)), format=PNG,
                                canvasObjects=(vp,))
        print('%s%s S13 p99 |MPa| skin %.1f lattice %.1f' % (t, tag, caps['SKIN-1'], caps['LATTICE-1']))
        o.close()
