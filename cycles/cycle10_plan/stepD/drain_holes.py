# -*- coding: utf-8 -*-
"""Step D: copy a global deck and cut drain holes through the -Y skin wall (build direction +Y, powder pools on the -Y wall).
A hole = every SKIN element whose centroid lies inside a cylinder of radius R along Y through (x, z), |y| > 16 (wall only).
Surface lines that reference removed elements are dropped. Lattice and the skin mesh itself are not changed otherwise.
shortcut: the hole edge follows the existing tets (stair-stepped at the 0.1-1.6 mm skin seed); the stress at the hole edge is a screen, not a converged value.
Run: python drain_holes.py <in.inp> <out.inp> x1,z1 [x2,z2 ...]
"""
import sys, numpy as np
R = 1.5
src, dst = sys.argv[1], sys.argv[2]
holes = [tuple(float(v) for v in a.split(',')) for a in sys.argv[3:]]
L = open(src).read().split('\n')
i_sk = L.index('*Part, name=SKIN'); i_end = L.index('*End Part', i_sk)
i_n = L.index('*Node', i_sk); i_e = next(i for i in range(i_n, i_end) if L[i].startswith('*Element'))
xyz = {}
for l in L[i_n + 1:i_e]:
    v = l.split(','); xyz[int(v[0])] = [float(t) for t in v[1:4]]
j = i_e + 1; dead = set()
while not L[j].startswith('*'):
    v = [int(t) for t in L[j].split(',')]
    c = np.mean([xyz[k] for k in v[1:5]], 0)
    if abs(c[1]) > 16.0 and c[1] < 0 and any((c[0] - x) ** 2 + (c[2] - z) ** 2 <= R * R for x, z in holes):
        dead.add(v[0])
    j += 1
out, sec = [], None
for i, l in enumerate(L):
    if i_sk < i < i_end and not l.startswith('*') and l.strip():
        if sec == 'el' or sec == 'surf':
            if int(l.split(',')[0]) in dead: continue
        elif sec == 'elset':
            keep = [t for t in l.split(',') if t.strip() and int(t) not in dead]
            if not keep: continue
            l = ', '.join(t.strip() for t in keep)
    if l.startswith('*'):
        u = l.upper()
        sec = 'el' if u.startswith('*ELEMENT') else 'surf' if (u.startswith('*SURFACE') and 'TYPE=ELEMENT' in u) else 'elset' if u.startswith('*ELSET') else None
    out.append(l)
open(dst, 'w').write('\n'.join(out))
print('removed %d skin elements for %d holes' % (len(dead), len(holes)))
assert dead, 'no element removed: check the hole positions'
