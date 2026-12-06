# -*- coding: utf-8 -*-
"""Junction detail STL with the 1.0 mm sheet-to-skin fillet: free faces of the snapped smooth submodel deck
(lattice + skin + fillet, h 0.10 mm, box ±4 mm), cut faces of the box excluded. Run: python export_junction_stl.py <deck.inp> <out.stl>"""
import sys, re, struct, numpy as np
txt = open(sys.argv[1]).read()
nd = np.array([[float(v) for v in l.split(',')] for l in re.search(r'\*Node\n(.*?)\n\*Element', txt, re.S).group(1).split('\n')])
xyz = nd[:, 1:]
conn = np.array([[int(v) for v in l.split(',')] for l in re.search(r'\*Element, type=C3D8, elset=ALLV\n(.*?)\n\*', txt, re.S).group(1).split('\n')])[:, 1:] - 1
drv = set(int(l.split(',')[0]) - 1 for l in txt.split('*Boundary\n')[1].split('*Output')[0].strip().split('\n'))
faces = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
fq = conn[:, faces].reshape(-1, 4); _u, inv, cnt = np.unique(np.sort(fq, 1), axis=0, return_inverse=True, return_counts=True)
free = fq[cnt[inv.ravel()] == 1]
free = free[~np.array([all(n in drv for n in f) for f in free])]   # drop faces lying on the cut box
T = xyz[np.concatenate([free[:, [0, 1, 2]], free[:, [0, 2, 3]]])]
n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
rec = np.zeros(len(T), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]); rec['n'] = n; rec['v'] = T
with open(sys.argv[2], 'wb') as fp:
    fp.write(b'C10 junction detail, 1.0 mm fillet, snapped'.ljust(80, b' ')); fp.write(struct.pack('<I', len(T))); fp.write(rec.tobytes())
print('triangles', len(T)); assert len(T) and np.isfinite(T).all()
