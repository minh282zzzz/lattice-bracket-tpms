# -*- coding: utf-8 -*-
"""C10 step 2: sheet wall thickness vs rho on one periodic unit cell (L = 10 mm, h = 0.0625 mm).
Reuses local_thickness() from lattice-bracket-tpms/src/07_printability/measure_wall_thickness.py (largest inscribed
sphere, the method behind the DACN unit-cell numbers). Thickness scales linearly with L: t(L) = t(10) * L / 10.
Self-check: reproduces the reported Diamond medians 0.56 mm (24 %) and 0.94 mm (35 %) within one voxel.
Run: python unitcell_sweep.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, r'D:\Claude\lattice-bracket-tpms\src\07_printability')
from measure_wall_thickness import tpms, local_thickness

L, N = 10.0, 160
h = L / N
g = (np.arange(N) + 0.5) * 2 * np.pi / N
X, Y, Z = np.meshgrid(g, g, g, indexing='ij')
RHOS = [0.20, 0.24, 0.26, 0.27, 0.28, 0.30, 0.32, 0.35, 0.36, 0.40, 0.45, 0.50]

rows = []
for name in ('diamond', 'gyroid'):
    f = np.abs(tpms(name, X, Y, Z))
    for rho in RHOS:
        t = local_thickness(f <= np.percentile(f, 100 * rho), h, 24)
        r = dict(type=name, rho=rho, median_L10=round(float(np.median(t)), 3), p5_L10=round(float(np.percentile(t, 5)), 3))
        rows.append(r)
        print('%-8s rho %.2f  median %.3f  p5 %.3f mm' % (name, rho, r['median_L10'], r['p5_L10']))

for r0, m0 in {0.24: 0.56, 0.35: 0.94}.items():
    m = [q['median_L10'] for q in rows if q['type'] == 'diamond' and q['rho'] == r0][0]
    assert abs(m - m0) <= h + 0.005, 'self-check failed at rho %.2f: %.3f vs %.2f' % (r0, m, m0)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'unitcell_sweep.json')
json.dump(dict(L=L, h=h, note='thickness scales with L', rows=rows), open(out, 'w'), indent=1)
print('self-check OK ->', out)
