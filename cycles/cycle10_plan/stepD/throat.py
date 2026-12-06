# -*- coding: utf-8 -*-
"""Step D: powder-escape throat of the Diamond sheet (L 12) on a 0.0625 mm grid.
Throat = diameter of the largest sphere that can travel through the void from one face of a 2x2x2 cell block to the
opposite face: largest r for which void voxels with EDT >= r still connect x=0 to x=end (bisection on r).
Threshold for rho uses the same sampled |f| quantile rule as the builders.
"""
import numpy as np, math
from scipy import ndimage
L, G = 12.0, 0.0625
def diamond(x, y, z):
    sx, cx, sy, cy, sz, cz = np.sin(x), np.cos(x), np.sin(y), np.cos(y), np.sin(z), np.cos(z)
    return sx*sy*sz + sx*cy*cz + cx*sy*cz + cx*cy*sz
rng = np.random.RandomState(0).uniform(0, 2*math.pi, (3, 400000))
f_ref = np.sort(np.abs(diamond(*rng)))
n = int(round(2 * L / G)); a = (np.arange(n) + 0.5) * G * 2 * math.pi / L
X, Y, Z = np.meshgrid(a, a, a, indexing='ij')
F = np.abs(diamond(X, Y, Z))
def throat(rho):
    void = F > f_ref[int(round(rho * (len(f_ref) - 1)))]
    edt = ndimage.distance_transform_edt(void) * G
    def ok(r):
        lab, _ = ndimage.label(edt >= r)
        c = np.intersect1d(np.unique(lab[0]), np.unique(lab[-1]))
        return (c > 0).any()
    lo, hi = 0.0, edt.max()
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if ok(mid) else (lo, mid)
    return 2 * lo, 1 - void.mean()
for rho in (0.27, 0.36):
    d, solid = throat(rho)
    print('rho %.2f (grid solid %.3f): throat diameter %.2f mm' % (rho, solid, d))
