# -*- coding: utf-8 -*-
"""Step D: overhang share of the frozen skin for 6 axis build directions, plus cavity low points (drain-hole sites).
Outer skin = SKIN_FREE faces minus SKIN_INNER faces. A face needs support when its outward normal points down
by more than 45 deg from the build plate's normal (n . b < -cos45). Faces within 0.5 mm of the lowest point sit on the plate.
"""
import numpy as np, sys, json
P = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_final_20261202\03_Skin_Mesh'
L = open(P + r'\skin_mesh.inp').read().split('\n')
sec = {l.split(',')[0] + l: i for i, l in enumerate(L) if l.startswith('*')}
def block(start):
    out = []
    for l in L[start + 1:]:
        if l.startswith('*'): break
        out.append(l)
    return out
idx = {l: i for i, l in enumerate(L) if l.startswith('*')}
i_node = next(i for l, i in idx.items() if l.startswith('*Node'))
nodes = np.array([[float(v) for v in l.split(',')] for l in block(i_node)])
xyz = np.zeros((int(nodes[:, 0].max()) + 1, 3)); xyz[nodes[:, 0].astype(int)] = nodes[:, 1:]
i_el = next(i for l, i in idx.items() if l.startswith('*Element'))
el = {int(r[0]): r[1:5] for r in ([int(v) for v in l.split(',') if v.strip()] for l in block(i_el)) if r}
# continuation lines (C3D10 has 11 numbers, may wrap) -- keep only rows with a label and 10 nodes
FACE = {'S1': (0, 1, 2), 'S2': (0, 3, 1), 'S3': (1, 3, 2), 'S4': (2, 3, 0)}
def surf(name):
    i = next(i for l, i in idx.items() if l.startswith('*Surface') and 'name=' + name in l)
    s = set()
    for l in block(i):
        if not l.strip(): continue
        e, f = [v.strip() for v in l.split(',')[:2]]
        if e.isdigit(): s.add((int(e), f))
        else:  # elset-based surface
            raise SystemExit('elset surface not handled: ' + l)
    return s
outer = surf('SKIN_FREE') - surf('SKIN_INNER')
inner = surf('SKIN_INNER')
def tri(fs):
    T = np.array([[xyz[el[e][k]] for k in FACE[f]] for e, f in fs])
    c4 = np.array([xyz[el[e]].mean(0) for e, f in fs])
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = 0.5 * np.linalg.norm(n, axis=1)
    n /= np.linalg.norm(n, axis=1)[:, None]
    cen = T.mean(1)
    n *= np.sign(((cen - c4) * n).sum(1))[:, None]   # outward = away from own element centroid
    return cen, n, a
cen, n, a = tri(outer)
icen, inn, ia = tri(inner)
c45 = np.cos(np.radians(45))
res = {}
for name, b in (('+X', (1, 0, 0)), ('-X', (-1, 0, 0)), ('+Y', (0, 1, 0)), ('-Y', (0, -1, 0)), ('+Z', (0, 0, 1)), ('-Z', (0, 0, -1))):
    b = np.array(b, float); h = cen.dot(b)
    down = (n.dot(b) < -c45) & (h > h.min() + 0.5)
    # cavity low point for this direction: lowest inner-skin face (the powder pools there)
    hi = icen.dot(b); low = icen[np.argsort(hi)[:3]]
    res[name] = {'overhang_area_mm2': round(float(a[down].sum()), 1), 'overhang_pct': round(100 * float(a[down].sum() / a.sum()), 2),
                 'cavity_low_points': np.round(low, 2).tolist()}
res['outer_area_mm2'] = round(float(a.sum()), 1)
assert abs(n.dot([0, 0, 1])).max() <= 1.0 + 1e-9 and a.sum() > 0
json.dump(res, open('overhang.json', 'w'), indent=1)
for k, v in res.items(): print(k, v)
