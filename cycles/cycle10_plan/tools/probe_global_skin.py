# -*- coding: utf-8 -*-
"""Read-only: max von Mises (integration points) of global SKIN-1 elements whose centroid lies within R of each probe point.
Run: abaqus python probe_global_skin.py <odb> x,y,z [x,y,z ...]"""
import sys, numpy as np
from odbAccess import openOdb
from abaqusConstants import INTEGRATION_POINT
R = 1.0
odb = openOdb(sys.argv[1], readOnly=True); inst = odb.rootAssembly.instances['SKIN-1']
xyz = dict((n.label, n.coordinates) for n in inst.nodes)
lab = np.array([e.label for e in inst.elements]); cen = np.array([np.mean([xyz[c] for c in e.connectivity[:4]], 0) for e in inst.elements])
mx = np.zeros(lab.max() + 1)
for b in odb.steps['Load'].frames[-1].fieldOutputs['S'].getSubset(region=inst, position=INTEGRATION_POINT).bulkDataBlocks:
    np.maximum.at(mx, np.asarray(b.elementLabels), np.asarray(b.mises).ravel())
for a in sys.argv[2:]:
    p = np.array([float(v) for v in a.split(',')]); d = np.linalg.norm(cen - p, axis=1); m = d <= R
    k = np.argmax(np.where(m, mx[lab], -1))
    print('probe %s: %d skin elems within %.1f mm, max %.1f MPa at %s (elem %d)' % (a, m.sum(), R, mx[lab][k], np.round(cen[k], 2).tolist(), lab[k]))
odb.close()
