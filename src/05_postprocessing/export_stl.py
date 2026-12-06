# -*- coding: utf-8 -*-
"""Export cycle-8 FE geometry to binary STL (abaqus python export_stl.py <type> [<type> ...]; env C8_TAG='_test').
Writes per type, in cycles/cycle8_real_lattice/<type><TAG>/ :
  c8_<type>_skin.stl     skin outer + inner surface: every free C3D10 face split into 4 triangles (mid-side nodes)
  c8_<type>_lattice.stl  exposed faces of the C3D8 lattice voxels (stair-stepped at the voxel size)
  c8_<type>_all.stl      both together (two overlapping shells; not a boolean union)
shortcut: the lattice surface is the voxel surface of the FE model, not a smooth marching-cubes surface; for printing,
upgrade to marching cubes on the TPMS field (needs scikit-image) and a boolean union with the skin.
"""
from __future__ import print_function
import os, sys, struct
import numpy as np

PROJECT_ROOT = os.environ.get(
    'LATTICE_PROJECT_ROOT',
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
)
ROOT = os.path.join(PROJECT_ROOT, 'cycles', 'cycle8_real_lattice')
TAG = os.environ.get('C8_TAG', '_test')
# C3D10 face -> (corner a, corner b, corner c, mid ab, mid bc, mid ca) as 0-based positions in the connectivity
F10 = {1: (0, 1, 2, 4, 5, 6), 2: (0, 3, 1, 7, 8, 4), 3: (1, 3, 2, 8, 9, 5), 4: (2, 3, 0, 9, 7, 6)}
# C3D8 faces (outward with standard Abaqus node order)
F8 = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))


def read_inp(path):
    part, sec = None, None
    nodes = {'SKIN': {}, 'LATTICE': {}}
    elems = {'SKIN': {}, 'LATTICE': {}}
    surf = []
    with open(path) as f:
        for L in f:
            if L.startswith('**'):
                continue
            if L.startswith('*'):
                k = L.lower()
                if k.startswith('*part'):
                    part = L.split('=')[1].strip().upper()
                elif k.startswith('*end part'):
                    part = None
                sec = None
                if part:
                    if k.startswith('*node') and not k.startswith('*node output'):
                        sec = 'n'
                    elif k.startswith('*element') and not k.startswith('*element output'):
                        sec = 'e'
                    elif k.startswith('*surface') and 'skin_free' in k:
                        sec = 's'
                continue
            if sec is None:
                continue
            p = L.split(',')
            if sec == 'n':
                nodes[part][int(p[0])] = (float(p[1]), float(p[2]), float(p[3]))
            elif sec == 'e':
                elems[part][int(p[0])] = [int(v) for v in p[1:]]
            elif sec == 's':
                surf.append((int(p[0]), int(p[1].strip()[1:])))
    return nodes, elems, surf


def write_stl(path, tris):
    tris = np.asarray(tris, dtype=np.float32).reshape(-1, 3, 3)
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    ln = np.linalg.norm(n, axis=1)
    n = n / np.where(ln > 0, ln, 1.0)[:, None]
    rec = np.zeros(len(tris), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    rec['n'], rec['v'] = n, tris
    with open(path, 'wb') as f:
        f.write(b'cycle8 FE geometry, mm'.ljust(80, b' '))
        f.write(struct.pack('<I', len(tris)))
        rec.tofile(f)
    print('  %s: %d triangles, %.1f MB' % (os.path.basename(path), len(tris), os.path.getsize(path) / 1e6))


def skin_tris(nodes, elems, surf):
    X = nodes['SKIN']
    out = []
    for el, s in surf:
        c = elems['SKIN'][el]
        a, b, cc, ab, bc, ca = [X[c[i]] for i in F10[s]]
        out += [(a, ab, ca), (ab, b, bc), (ca, bc, cc), (ab, bc, ca)]
    return np.array(out)


def lattice_tris(nodes, elems):
    labs = np.array(sorted(nodes['LATTICE']))
    X = np.array([nodes['LATTICE'][k] for k in labs])
    conn = np.searchsorted(labs, np.array(list(elems['LATTICE'].values())))
    faces = np.concatenate([conn[:, f] for f in F8])                      # (6*ne, 4) node indices
    key = np.sort(faces, axis=1)
    _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    ext = faces[cnt[inv] == 1]                                            # faces not shared by two voxels
    q = X[ext]
    return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])


def selftest():
    # one unit voxel -> 6 exposed faces -> 12 triangles, volume via divergence theorem = 1
    nodes = {'LATTICE': dict((i + 1, p) for i, p in enumerate(
        [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]))}
    t = lattice_tris(nodes, {'LATTICE': {1: list(range(1, 9))}})
    vol = np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6.0
    assert len(t) == 12 and abs(vol - 1.0) < 1e-9, (len(t), vol)


selftest()
for T in sys.argv[1:] or ['gyroid', 'diamond', 'iwp', 'schwarzp']:
    d = os.path.join(ROOT, T + TAG)
    inp = os.path.join(d, 'c8_%s.inp' % T)
    assert os.path.isfile(inp), 'missing ' + inp
    print(T)
    nodes, elems, surf = read_inp(inp)
    assert surf and elems['SKIN'] and elems['LATTICE'], 'inp parse failed for ' + inp
    s, l = skin_tris(nodes, elems, surf), lattice_tris(nodes, elems)
    write_stl(os.path.join(d, 'c8_%s_skin.stl' % T), s)
    write_stl(os.path.join(d, 'c8_%s_lattice.stl' % T), l)
    write_stl(os.path.join(d, 'c8_%s_all.stl' % T), np.concatenate([s, l]))
