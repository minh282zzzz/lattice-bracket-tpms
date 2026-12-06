# -*- coding: utf-8 -*-
"""Render the explicit voxel lattice mesh (LATTICE-1 only, undeformed, element edges on):
an iso view of the whole core and a close-up, plus the skin + lattice pair for context.
Run: set MESH_ODB=<job.odb> and MESH_OUT=<out_dir>, then abaqus cae noGUI=render_lattice_mesh.py
"""
from abaqus import *
from abaqusConstants import *
import os
import visualization
import displayGroupOdbToolset as dgo

odb_path, out_dir = os.environ.get('MESH_ODB'), os.environ.get('MESH_OUT')
assert odb_path and out_dir, 'set MESH_ODB and MESH_OUT'
if not os.path.exists(out_dir):
    os.makedirs(out_dir)

session.graphicsOptions.setValues(backgroundStyle=SOLID, backgroundColor='#FFFFFF')
vp = session.viewports['Viewport: 1']
vp.makeCurrent()
vp.setValues(origin=(0, 0), width=280, height=180)
vp.viewportAnnotationOptions.setValues(triad=ON, legend=OFF, title=OFF, state=OFF, compass=OFF, triadColor='#000000')
odb = session.openOdb(name=odb_path, readOnly=True)
vp.setValues(displayedObject=odb)
vp.odbDisplay.display.setValues(plotState=(UNDEFORMED,))
session.printOptions.setValues(vpDecorations=OFF, reduceColors=False)
ISO = dict(cameraPosition=(320.0, -280.0, 250.0), cameraTarget=(62.0, 0.0, 40.0), cameraUpVector=(0.0, 0.0, 1.0))


def shot(instances, name, zoom=1.0, edges=ALL):
    vp.odbDisplay.displayGroup.replace(leaf=dgo.LeafFromPartInstance(partInstanceName=instances))
    vp.odbDisplay.commonOptions.setValues(visibleEdges=edges, edgeColorFillShade='#202020')
    vp.view.setValues(**ISO)
    vp.view.fitView()
    if zoom != 1.0:
        vp.view.zoom(zoomFactor=zoom, mode=ABSOLUTE)
    session.printToFile(fileName=os.path.join(out_dir, name), format=PNG, canvasObjects=(vp,))
    print('wrote', name)


shot(('LATTICE-1',), 'lattice_mesh_iso')
shot(('LATTICE-1',), 'lattice_mesh_zoom', zoom=3.5)
shot(('SKIN-1', 'LATTICE-1'), 'skin_lattice_mesh_iso', edges=FEATURE)
odb.close()
