# -*- coding: utf-8 -*-
"""Dump element centroid, element-max von Mises and lattice flag of a submodel ODB to npz (read-only).
Run: abaqus python dump_sub_field.py <odb_prefix> <meta.npz> <out.npz>"""
import sys, numpy as np
from odbAccess import openOdb
from abaqusConstants import INTEGRATION_POINT
pre, meta, out = sys.argv[1:4]
odb = openOdb(pre + '.odb', readOnly=True); inst = odb.rootAssembly.instances['PART-1-1']
xyz = dict((nd.label, nd.coordinates) for nd in inst.nodes)
lab = np.array([el.label for el in inst.elements]); cen = np.array([np.mean([xyz[c] for c in el.connectivity], 0) for el in inst.elements])
mx = np.zeros(lab.max() + 1)
for blk in odb.steps['SUB'].frames[-1].fieldOutputs['S'].getSubset(position=INTEGRATION_POINT).bulkDataBlocks:
    np.maximum.at(mx, np.asarray(blk.elementLabels), np.asarray(blk.mises).ravel())
m = np.load(meta)
np.savez(out, cen=cen, s=mx[lab], is_lat=m['is_lat'], h=m['h'])
print('wrote', out, len(lab))
