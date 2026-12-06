# -*- coding: utf-8 -*-
"""Cycle-8 result pictures (abaqus cae noGUI=plot_contours_L8.py ; env C8_TAGS='_coarse,_test').
Per finished job: Mises contour (no mesh lines, Z up) for: whole part iso, skin only iso, lattice only iso,
lattice only cut-view from +y (y=0 side), and the undeformed mesh of skin + lattice.
Writes PNGs to cycles/cycle8_real_lattice/figures/.
"""
from abaqus import *
from abaqusConstants import *
from caeModules import *
import os, json
import displayGroupOdbToolset as dgo

PROJECT_ROOT = os.environ.get(
    'LATTICE_PROJECT_ROOT',
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    if '__file__' in globals() else os.getcwd()
)
ROOT = os.path.join(PROJECT_ROOT, 'cycles', 'cycle8_real_lattice')
OUT = os.path.join(ROOT, 'figures')
if not os.path.exists(OUT):
    os.makedirs(OUT)
TAGS = os.environ.get('C8_TAGS', '_coarse,_test').split(',')
TYPES = ('gyroid', 'diamond', 'iwp', 'schwarzp')
vp = session.viewports['Viewport: 1']
vp.setValues(width=260, height=180)
session.graphicsOptions.setValues(backgroundStyle=SOLID, backgroundColor='#FFFFFF')
vp.viewportAnnotationOptions.setValues(triad=ON, title=OFF, state=OFF, compass=OFF, legendFont='-*-arial-bold-r-normal-*-*-140-*-*-p-*-*-*')
session.printOptions.setValues(vpDecorations=OFF, reduceColors=False)


def camera(view):
    c = (62.0, 0.0, 42.0)
    d = {'iso': ((1.0, -1.0, 0.8), (0, 0, 1)), 'side': ((0.0, 1.0, 0.0), (0, 0, 1))}[view]
    vp.view.setValues(cameraTarget=c, cameraPosition=tuple(c[i] + 400 * d[0][i] for i in range(3)),
                      cameraUpVector=d[1])
    vp.view.fitView()


def shot(name):
    session.printToFile(fileName=os.path.join(OUT, name), format=PNG, canvasObjects=(vp,))


done = []
for tag in TAGS:
    for t in TYPES:
        odbp = os.path.join(ROOT, t + tag, 'c8_%s.odb' % t)
        if not os.path.exists(odbp):
            continue
        o = session.openOdb(name=odbp, readOnly=True)
        vp.setValues(displayedObject=o)
        vp.odbDisplay.setPrimaryVariable(variableLabel='S', outputPosition=INTEGRATION_POINT, refinement=(INVARIANT, 'Mises'))
        vp.odbDisplay.commonOptions.setValues(visibleEdges=FREE)
        res = os.path.join(ROOT, t + tag, 'c8_%s_results.json' % t)
        r = json.load(open(res)) if os.path.exists(res) else None
        cap = r['skin']['p999_vm'] if r else 450.0
        vp.odbDisplay.contourOptions.setValues(maxAutoCompute=OFF, maxValue=cap, minAutoCompute=OFF, minValue=0.0,
                                               contourStyle=CONTINUOUS)
        base = 'c8%s_%s' % (tag, t)
        for what, inst in (('whole', None), ('skin', 'SKIN-1'), ('lattice', 'LATTICE-1')):
            if inst:
                leaf = dgo.LeafFromPartInstance(partInstanceName=(inst,))
                vp.odbDisplay.displayGroup.replace(leaf=leaf)
                if what == 'lattice':
                    lc = r['lattice']['p999_vm'] if r else 150.0
                    vp.odbDisplay.contourOptions.setValues(maxValue=lc)
            else:
                vp.odbDisplay.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=('SKIN-1', 'LATTICE-1')))
            vp.odbDisplay.display.setValues(plotState=(CONTOURS_ON_DEF,))
            camera('iso')
            shot(base + '_mises_%s_iso' % what)
            if what == 'lattice':
                camera('side')
                shot(base + '_mises_lattice_side')
        # undeformed mesh, element edges on
        vp.odbDisplay.contourOptions.setValues(maxValue=cap)
        vp.odbDisplay.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=('SKIN-1', 'LATTICE-1')))
        vp.odbDisplay.display.setValues(plotState=(UNDEFORMED,))
        vp.odbDisplay.commonOptions.setValues(visibleEdges=ALL)
        camera('iso')
        shot(base + '_mesh_iso')
        o.close()
        done.append(base)
print('plotted:', done)
