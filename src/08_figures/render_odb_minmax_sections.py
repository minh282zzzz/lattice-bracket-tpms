# -*- coding: utf-8 -*-
"""Final Cycle Upgraded Abaqus/Viewer ODB Renderer:
  - Pure white background & crisp white-boxed legend with explicit Min/Max values, Element & Node IDs
  - On-model Max/Min stress location markers (showMaxLocation=ON, showMinLocation=ON)
  - Full-bracket isometric, outer-skin isometric, full-lattice side (-y), AND y=0 half-cut views
    (keeping y >= 0 viewed from -y so the top-left legend sits in 100% clear white space!)
  - Von Mises (S, Mises), In-Plane Transverse Shear (S, S13), and Tresca (S, Tresca)
  - Also renders Tier-2 h = 0.20 mm C3D8I hotspot submodel & exports Final Cycle |S13| p99/max stats JSON.
Run from scratch directory: abaqus.bat viewer noGUI=..\figures\render_odb_minmax_sections.py
"""
from abaqus import *
from abaqusConstants import *
import json
import os
import numpy as np
import visualization
import displayGroupOdbToolset as dgo

PROJECT_ROOT = os.environ.get(
    'LATTICE_PROJECT_ROOT',
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    if '__file__' in globals() else os.getcwd()
)
T1_DIR = os.path.join(PROJECT_ROOT, 'cycles', 'cycle_final_20261202', '04_Simulations_Tier1')
T2_DIR = os.path.join(PROJECT_ROOT, 'cycles', 'cycle_final_20261202', '05_Verification_Tier2')
OUT_DIR = os.path.join(PROJECT_ROOT, 'cycles', 'cycle_final_20261202', '02_Figures')
if not os.path.exists(OUT_DIR):
    os.makedirs(OUT_DIR)

session.graphicsOptions.setValues(backgroundStyle=SOLID, backgroundColor='#FFFFFF')
vp = session.viewports['Viewport: 1']
vp.makeCurrent()
vp.setValues(origin=(0, 0), width=330, height=170)
vp.viewportAnnotationOptions.setValues(
    triad=ON, legend=ON, title=OFF, state=OFF, compass=OFF,
    legendBackgroundStyle=MATCH, legendBox=ON, legendTextColor='#000000',
    legendMinMax=ON, legendPosition=(1, 98),
    triadColor='#000000', triadPosition=(5, 8),
    legendFont='-*-arial-bold-r-normal-*-*-120-*-*-p-*-*-*',
)
session.printOptions.setValues(vpDecorations=OFF, reduceColors=False)


def set_camera_side():
    vp.view.setValues(
        cameraPosition=(58.0, -450.0, 42.0),
        cameraTarget=(58.0, 0.0, 42.0),
        cameraUpVector=(0.0, 0.0, 1.0),
    )
    vp.view.fitView()
    vp.view.zoom(zoomFactor=0.72)
    vp.view.pan(xFraction=0.10, yFraction=0.0)


def set_camera_iso():
    vp.view.setValues(
        cameraPosition=(320.0, -280.0, 250.0),
        cameraTarget=(62.0, 0.0, 40.0),
        cameraUpVector=(0.0, 0.0, 1.0),
    )
    vp.view.fitView()
    vp.view.zoom(zoomFactor=0.72)
    vp.view.pan(xFraction=0.10, yFraction=0.0)


def configure_contour(od, var_kind, vmax, vmin):
    if var_kind == 'Mises':
        od.setPrimaryVariable(variableLabel='S', outputPosition=INTEGRATION_POINT, refinement=(INVARIANT, 'Mises'))
    elif var_kind == 'Tresca':
        od.setPrimaryVariable(variableLabel='S', outputPosition=INTEGRATION_POINT, refinement=(INVARIANT, 'Tresca'))
    elif var_kind == 'S13':
        od.setPrimaryVariable(variableLabel='S', outputPosition=INTEGRATION_POINT, refinement=(COMPONENT, 'S13'))
    od.contourOptions.setValues(
        contourType=BANDED, contourStyle=CONTINUOUS,
        maxAutoCompute=OFF, maxValue=vmax,
        minAutoCompute=OFF, minValue=vmin,
        showMaxLocation=ON, showMinLocation=ON,
        spectrum='Rainbow',
    )


def snap(name):
    session.printToFile(fileName=os.path.join(OUT_DIR, name), format=PNG, canvasObjects=(vp,))


def extract_s13_stats(odb):
    out = {}
    frame = odb.steps['Load'].frames[-1]
    s_field = frame.fieldOutputs['S']
    for inst_name in ('SKIN-1', 'LATTICE-1'):
        if inst_name not in odb.rootAssembly.instances.keys():
            continue
        sub = s_field.getSubset(region=odb.rootAssembly.instances[inst_name])
        vals = np.array([v.data[4] for v in sub.values], dtype=np.float64)
        abs_v = np.abs(vals)
        out[inst_name] = {
            's13_min_MPa': round(float(vals.min()), 2),
            's13_max_MPa': round(float(vals.max()), 2),
            'abs_s13_p99_MPa': round(float(np.percentile(abs_v, 99.0)), 2),
            'abs_s13_p999_MPa': round(float(np.percentile(abs_v, 99.9)), 2),
            'abs_s13_mean_MPa': round(float(abs_v.mean()), 2),
        }
    return out


shear_summary = {}


def process_job(job_name, render_modes, collect_shear=False):
    odb_path = os.path.join(T1_DIR, job_name + '.odb')
    if not os.path.exists(odb_path):
        print('SKIP missing:', odb_path)
        return
    odb = session.openOdb(name=odb_path, readOnly=True)
    vp.setValues(displayedObject=odb)
    od = vp.odbDisplay

    if collect_shear:
        shear_summary[job_name] = extract_s13_stats(odb)
        print('S13 stats', job_name, shear_summary[job_name])

    for spec in render_modes:
        mode, var_kind, vmax, vmin, out_name = spec
        if mode == 'whole_iso':
            od.setValues(viewCut=OFF)
            od.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=('SKIN-1', 'LATTICE-1')))
            od.display.setValues(plotState=(CONTOURS_ON_DEF,))
            od.commonOptions.setValues(visibleEdges=FEATURE)
            configure_contour(od, var_kind, vmax, vmin)
            set_camera_iso()
        elif mode == 'skin_iso':
            od.setValues(viewCut=OFF)
            od.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=('SKIN-1',)))
            od.display.setValues(plotState=(CONTOURS_ON_DEF,))
            od.commonOptions.setValues(visibleEdges=FEATURE)
            configure_contour(od, var_kind, vmax, vmin)
            set_camera_iso()
        elif mode == 'lattice_side':
            od.setValues(viewCut=OFF)
            od.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=('LATTICE-1',)))
            od.display.setValues(plotState=(CONTOURS_ON_DEF,))
            od.commonOptions.setValues(visibleEdges=NONE)
            configure_contour(od, var_kind, vmax, vmin)
            set_camera_side()
        elif mode == 'cutY0_whole':
            od.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=('SKIN-1', 'LATTICE-1')))
            od.display.setValues(plotState=(CONTOURS_ON_UNDEF,))
            od.commonOptions.setValues(visibleEdges=FEATURE)
            od.viewCuts['Y-Plane'].setValues(position=0.0, showModelAboveCut=True, showModelBelowCut=False, showModelOnCut=True)
            od.setValues(viewCutNames=('Y-Plane',), viewCut=ON)
            configure_contour(od, var_kind, vmax, vmin)
            set_camera_side()
        elif mode == 'cutY0_lattice':
            od.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=('LATTICE-1',)))
            od.display.setValues(plotState=(CONTOURS_ON_UNDEF,))
            od.commonOptions.setValues(visibleEdges=NONE)
            od.viewCuts['Y-Plane'].setValues(position=0.0, showModelAboveCut=True, showModelBelowCut=False, showModelOnCut=True)
            od.setValues(viewCutNames=('Y-Plane',), viewCut=ON)
            configure_contour(od, var_kind, vmax, vmin)
            set_camera_side()
        snap(out_name)
    odb.close()
    print('Rendered:', job_name)


# 1. Graded Diamond Winner
process_job('final_diamond_graded_24_36', [
    ('whole_iso',     'Mises',  550.0,    0.0, 'odb_v2_graded_whole_iso'),
    ('skin_iso',      'Mises',  500.0,    0.0, 'odb_v2_graded_skin_iso'),
    ('lattice_side',  'Mises',  450.0,    0.0, 'odb_v2_graded_lattice_side'),
    ('cutY0_whole',   'Mises',  500.0,    0.0, 'odb_v2_graded_cutY0_mises_whole'),
    ('cutY0_lattice', 'Mises',  450.0,    0.0, 'odb_v2_graded_cutY0_mises_lattice'),
    ('cutY0_whole',   'S13',    120.0, -120.0, 'odb_v2_graded_cutY0_S13_whole'),
    ('cutY0_lattice', 'S13',    120.0, -120.0, 'odb_v2_graded_cutY0_S13_lattice'),
    ('cutY0_lattice', 'Tresca', 450.0,    0.0, 'odb_v2_graded_cutY0_Tresca_lattice'),
], collect_shear=True)

# 2. Iso-Mass Uniform Control
process_job('final_diamond_unif_isomass', [
    ('lattice_side',  'Mises',  450.0,    0.0, 'odb_v2_unif_isomass_lattice_side'),
    ('cutY0_lattice', 'Mises',  450.0,    0.0, 'odb_v2_unif_isomass_cutY0_mises_lattice'),
    ('cutY0_lattice', 'S13',    120.0, -120.0, 'odb_v2_unif_isomass_cutY0_S13_lattice'),
], collect_shear=True)

# 3. Five TPMS at 35% (full side + y=0 half-cut Mises & S13)
for tpms_nm in ('diamond', 'gyroid', 'schwarzp', 'iwp', 'splitp'):
    process_job('final_%s_r35' % tpms_nm, [
        ('lattice_side',  'Mises', 450.0,    0.0, 'odb_v2_%s_r35_lattice_side' % tpms_nm),
        ('cutY0_lattice', 'Mises', 450.0,    0.0, 'odb_v2_%s_r35_cutY0_mises_lattice' % tpms_nm),
        ('cutY0_lattice', 'S13',   120.0, -120.0, 'odb_v2_%s_r35_cutY0_S13_lattice' % tpms_nm),
    ], collect_shear=True)

# 4. Gyroid 20% Method 1 Collar Restoration
process_job('final_gyroid_r20', [
    ('lattice_side',  'Mises', 450.0, 0.0, 'odb_v2_gyroid_r20_lattice_side'),
], collect_shear=False)

# 5. Tier-2 h = 0.20 mm C3D8I Local Hotspot Submodel (strict LATTICE_V + exact >= 1.5 mm interior core)
sub_odb_path = os.path.join(T2_DIR, 'sub_h020_box7_c3d8i.odb')
if os.path.exists(sub_odb_path):
    odb = session.openOdb(name=sub_odb_path, readOnly=True)
    vp.setValues(displayedObject=odb)
    od = vp.odbDisplay
    od.setValues(viewCut=OFF)
    inst = odb.rootAssembly.instances['PART-1-1']

    # (a) Strictly LATTICE_V (79,226 C3D8I elements, hiding SKIN_V)
    od.displayGroup.replace(leaf=dgo.LeafFromElementSets(elementSets=('PART-1-1.LATTICE_V',)))
    od.display.setValues(plotState=(CONTOURS_ON_DEF,))
    od.commonOptions.setValues(visibleEdges=FEATURE)
    configure_contour(od, 'Mises', 550.0, 0.0)
    vp.view.setValues(cameraPosition=(135.0, -32.0, 88.0), cameraTarget=(102.6, -0.2, 66.6), cameraUpVector=(0.0, 0.0, 1.0))
    vp.view.fitView()
    vp.view.zoom(zoomFactor=0.72)
    vp.view.pan(xFraction=0.10, yFraction=0.0)
    snap('odb_v2_sub_h020_c3d8i_lat')

    # (b) Exact interior LATTICE_V core (>= 1.5 mm inward from all 6 cut faces, 38,958 elements)
    coords = {nd.label: nd.coordinates for nd in inst.nodes}
    xs_all = [c[0] for c in coords.values()]
    ys_all = [c[1] for c in coords.values()]
    zs_all = [c[2] for c in coords.values()]
    bx0, bx1 = min(xs_all), max(xs_all)
    by0, by1 = min(ys_all), max(ys_all)
    bz0, bz1 = min(zs_all), max(zs_all)
    int_labels = []
    for el in inst.elementSets['LATTICE_V'].elements:
        pts = [coords[nid] for nid in el.connectivity]
        cx = cy = cz = 0.0
        for p in pts:
            cx += p[0] / 8.0
            cy += p[1] / 8.0
            cz += p[2] / 8.0
        if (bx0 + 1.5 <= cx <= bx1 - 1.5) and (by0 + 1.5 <= cy <= by1 - 1.5) and (bz0 + 1.5 <= cz <= bz1 - 1.5):
            int_labels.append(str(el.label))
    od.displayGroup.replace(leaf=dgo.LeafFromElementLabels(partInstanceName='PART-1-1', elementLabels=tuple(int(x) for x in int_labels)))
    od.display.setValues(plotState=(CONTOURS_ON_DEF,))
    od.commonOptions.setValues(visibleEdges=FEATURE)
    configure_contour(od, 'Mises', 550.0, 0.0)
    vp.view.setValues(cameraPosition=(135.0, -32.0, 88.0), cameraTarget=(102.6, -0.2, 66.6), cameraUpVector=(0.0, 0.0, 1.0))
    vp.view.fitView()
    vp.view.zoom(zoomFactor=0.72)
    vp.view.pan(xFraction=0.10, yFraction=0.0)
    snap('odb_v2_sub_h020_c3d8i_int')

    odb.close()
    print('Rendered sub_h020_box7_c3d8i LATTICE_V + interior (%d elems)' % len(int_labels))

with open(os.path.join(T1_DIR, 'tier1_shear_stats.json'), 'w') as fp:
    json.dump(shear_summary, fp, indent=2)
print('ALL ODB RENDERS + SHEAR STATS COMPLETE!')
