# -*- coding: utf-8 -*-
"""Final Cycle Phase 3: Render crisp Abaqus Viewer ODB contour plots (white background,
explicit S, Mises legend capped at p99.9 / uniform scale) for the Graded Diamond winner
and all 5 TPMS topologies at rho = 35% (showing full filled bearing ring!).
Run from scratch directory: abaqus viewer noGUI=render_odb_views.py
"""
from abaqus import *
from abaqusConstants import *
import os
import visualization
import displayGroupOdbToolset as dgo

PROJECT_ROOT = os.environ.get(
    'LATTICE_PROJECT_ROOT',
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    if '__file__' in globals() else os.getcwd()
)
T1_DIR = os.path.join(PROJECT_ROOT, 'cycles', 'cycle_final_20261202', '04_Simulations_Tier1')
OUT_DIR = os.path.join(PROJECT_ROOT, 'cycles', 'cycle_final_20261202', '02_Figures')
if not os.path.exists(OUT_DIR):
    os.makedirs(OUT_DIR)

session.graphicsOptions.setValues(backgroundStyle=SOLID, backgroundColor='#FFFFFF')
vp = session.viewports['Viewport: 1']
vp.makeCurrent()
vp.setValues(origin=(0, 0), width=280, height=195)
vp.viewportAnnotationOptions.setValues(
    triad=ON, legend=ON, title=OFF, state=OFF, compass=OFF,
    legendBackgroundStyle=OTHER, legendBox=OFF, legendTextColor='#000000',
    triadColor='#000000', legendFont='-*-arial-bold-r-normal-*-*-140-*-*-p-*-*-*'
)


def render_job(job_name, mode, out_png, max_cap=550.0):
    odb_path = os.path.join(T1_DIR, job_name + '.odb')
    if not os.path.exists(odb_path):
        print('SKIP missing ODB:', odb_path)
        return
    odb = session.openOdb(name=odb_path, readOnly=True)
    vp.setValues(displayedObject=odb)
    if mode == 'lattice_side':
        leaf = dgo.LeafFromPartInstance(partInstanceName=('LATTICE-1',))
        vp.odbDisplay.displayGroup.replace(leaf=leaf)
        vp.view.setValues(
            cameraPosition=(62.0, -450.0, 42.0),
            cameraTarget=(62.0, 0.0, 42.0),
            cameraUpVector=(0.0, 0.0, 1.0),
        )
    elif mode == 'whole_iso':
        leaf = dgo.LeafFromPartInstance(partInstanceName=('SKIN-1', 'LATTICE-1'))
        vp.odbDisplay.displayGroup.replace(leaf=leaf)
        vp.view.setValues(
            cameraPosition=(320.0, -280.0, 250.0),
            cameraTarget=(62.0, 0.0, 40.0),
            cameraUpVector=(0.0, 0.0, 1.0),
        )
    elif mode == 'skin_iso':
        leaf = dgo.LeafFromPartInstance(partInstanceName=('SKIN-1',))
        vp.odbDisplay.displayGroup.replace(leaf=leaf)
        vp.view.setValues(
            cameraPosition=(320.0, -280.0, 250.0),
            cameraTarget=(62.0, 0.0, 40.0),
            cameraUpVector=(0.0, 0.0, 1.0),
        )

    vp.odbDisplay.setPrimaryVariable(
        variableLabel='S', outputPosition=INTEGRATION_POINT,
        refinement=(INVARIANT, 'Mises'),
    )
    vp.odbDisplay.display.setValues(plotState=(CONTOURS_ON_DEF,))
    vp.odbDisplay.contourOptions.setValues(
        contourType=BANDED,
        contourStyle=CONTINUOUS,
        maxAutoCompute=OFF, maxValue=max_cap,
        minAutoCompute=OFF, minValue=0.0,
    )
    vp.odbDisplay.commonOptions.setValues(
        visibleEdges=FEATURE if mode != 'lattice_side' else NONE
    )
    vp.view.fitView()
    session.printOptions.setValues(vpDecorations=OFF, reduceColors=False)
    session.printToFile(fileName=os.path.join(OUT_DIR, out_png), format=PNG, canvasObjects=(vp,))
    odb.close()


render_job('final_diamond_graded_24_36', 'whole_iso', 'odb_graded_whole_iso.png', max_cap=550.0)
render_job('final_diamond_graded_24_36', 'lattice_side', 'odb_graded_lattice_side.png', max_cap=450.0)
render_job('final_diamond_graded_24_36', 'skin_iso', 'odb_graded_skin_iso.png', max_cap=500.0)
render_job('final_diamond_unif_isomass', 'lattice_side', 'odb_unif_isomass_lattice_side.png', max_cap=450.0)
for tpms_nm in ('diamond', 'gyroid', 'schwarzp', 'iwp', 'splitp'):
    render_job('final_%s_r35' % tpms_nm, 'lattice_side', 'odb_%s_r35_lattice_side.png' % tpms_nm, max_cap=450.0)
render_job('final_gyroid_r20', 'lattice_side', 'odb_gyroid_r20_lattice_side.png', max_cap=450.0)
print('Rendered all ODB contour figures to', OUT_DIR)
