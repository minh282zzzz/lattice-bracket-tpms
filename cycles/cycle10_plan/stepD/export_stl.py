# -*- coding: utf-8 -*-
"""Condition 5: smooth printable STL of the C10 lattice from the global voxel deck (h 0.45).
Free-surface lattice nodes (not tied to the skin) are moved onto the graded Diamond level set |f| = th(rho(x))
by Newton steps (move <= 0.75 h); quad free faces become 2 triangles; binary STL.
shortcut: h 0.45 grid, so features under ~0.5 mm are smoothed out; the skin is not exported (it is the CAD solid already).
Run: python export_stl.py <global.inp> <out.stl> [rho_hot]
"""
import sys, math, struct, numpy as np
src, dst = sys.argv[1], sys.argv[2]; rho_hot = float(sys.argv[3]) if len(sys.argv) > 3 else 0.36
L, H = 12.0, 0.45; K = 2 * math.pi / L
def diamond(x, y, z):
    sx, cx, sy, cy, sz, cz = np.sin(x), np.cos(x), np.sin(y), np.cos(y), np.sin(z), np.cos(z)
    return sx*sy*sz + sx*cy*cz + cx*sy*cz + cx*cy*sz
def box_w(px, pz, x0=100., x1=121., z0=22., z1=75., blend=2.):   # same as smooth_box_weight in the builders
    dx = np.maximum(np.maximum(x0 - px, px - x1), 0); dz = np.maximum(np.maximum(z0 - pz, pz - z1), 0)
    do = np.hypot(dx, dz); di = np.minimum(np.minimum(px - x0, x1 - px), np.minimum(pz - z0, z1 - pz))
    sd = np.where(do > 0, do, -di); u = np.clip((0.5 * blend - sd) / blend, 0, 1)
    return 0.5 - 0.5 * np.cos(math.pi * u)
rng = np.random.RandomState(0).uniform(0, 2 * math.pi, (3, 400000)); f_ref = np.sort(np.abs(diamond(*rng)))
def g(p):
    rho = np.clip(0.27 + box_w(p[:, 0], p[:, 2]) * (rho_hot - 0.27), 0.27, rho_hot)
    th = f_ref[np.clip((rho * (len(f_ref) - 1)).astype(int), 0, len(f_ref) - 1)]
    return np.abs(diamond(K * p[:, 0], K * p[:, 1], K * p[:, 2])) - th
Ls = open(src).read().split('\n')
i0 = Ls.index('*Part, name=LATTICE'); i_n = Ls.index('*Node', i0)
i_e = next(i for i in range(i_n, len(Ls)) if Ls[i].startswith('*Element'))
nd = np.array([[float(v) for v in l.split(',')] for l in Ls[i_n + 1:i_e]])
lab = nd[:, 0].astype(int); pos = np.zeros(lab.max() + 1, int); pos[lab] = np.arange(len(lab)); xyz0 = nd[:, 1:]
j = i_e + 1; conn = []
while not Ls[j].startswith('*'):
    conn.append([int(v) for v in Ls[j].split(',')][1:]); j += 1
conn = pos[np.array(conn)]
i_t = next(i for i in range(j, len(Ls)) if Ls[i].startswith('*Nset, nset=LAT_TIE'))
tie = []; k = i_t + 1
while not Ls[k].startswith('*'):
    tie += [int(v) for v in Ls[k].split(',') if v.strip()]; k += 1
tie = set(pos[np.array(tie)].tolist())
faces = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])  # outward for C3D8
fq = conn[:, faces].reshape(-1, 4); key = np.sort(fq, 1)
_u, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
free = fq[cnt[inv.ravel()] == 1]
surf = np.array(sorted(set(np.unique(free).tolist()) - tie))
p = xyz0[surf].copy(); e = 1e-3
for _ in range(6):
    f = g(p); gr = np.stack([(g(p + e * np.eye(3)[c]) - g(p - e * np.eye(3)[c])) / (2 * e) for c in range(3)], 1)
    p -= (f / np.maximum((gr * gr).sum(1), 1e-6))[:, None] * gr
    d = p - xyz0[surf]; dn = np.linalg.norm(d, axis=1)
    p = xyz0[surf] + d * np.minimum(1, 0.75 * H / np.maximum(dn, 1e-12))[:, None]
xyz = xyz0.copy(); xyz[surf] = p
res = np.abs(g(p))
tris = np.concatenate([free[:, [0, 1, 2]], free[:, [0, 2, 3]]])
T = xyz[tris]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
with open(dst, 'wb') as fp:
    fp.write(b'C10 graded Diamond lattice, level-set snapped'.ljust(80, b' ')); fp.write(struct.pack('<I', len(T)))
    rec = np.zeros(len(T), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]); rec['n'] = n; rec['v'] = T
    fp.write(rec.tobytes())
print('triangles %d, snapped nodes %d, |f-th| p50 %.4f p99 %.4f (field units), file %s' % (len(T), len(surf), np.median(res), np.percentile(res, 99), dst))
assert len(T) > 0 and np.isfinite(T).all()
