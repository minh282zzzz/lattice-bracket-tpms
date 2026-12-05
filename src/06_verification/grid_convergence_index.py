# Grid Convergence Index from three meshes (Celik et al. 2008, J. Fluids Eng. 130, 078001).
# usage: python grid_convergence_index.py h_fine h_mid h_coarse q_fine q_mid q_coarse     (no arguments: self-test + project data)
import math, sys


def gci(h1, h2, h3, f1, f2, f3, fs=1.25):
    r21, r32 = h2 / h1, h3 / h2
    e21, e32 = f2 - f1, f3 - f2
    if e21 == 0 or e32 == 0:
        return dict(status='no change between meshes')
    ratio = e21 / e32
    if ratio < 0:
        return dict(status='OSCILLATORY (no order can be claimed)')
    if ratio >= 1:                                         # fine-mesh change not smaller than the coarse one
        return dict(status='DIVERGENT (change does not shrink on refinement)', r=(r21, r32))
    s = 1.0 if e32 / e21 > 0 else -1.0
    p = 1.0
    for _ in range(200):                                   # fixed-point iteration for the observed order
        q = math.log((r21 ** p - s) / (r32 ** p - s))
        p = abs(math.log(abs(e32 / e21)) + q) / math.log(r21)
    ext = (r21 ** p * f1 - f2) / (r21 ** p - 1)
    err = fs * abs((f1 - f2) / f1) / (r21 ** p - 1)
    return dict(status='monotonic', order=p, extrapolated=ext, gci_fine_pct=100 * err, r=(r21, r32))


if __name__ == '__main__':
    if len(sys.argv) == 7:
        print(gci(*map(float, sys.argv[1:])))
        sys.exit()
    exact = lambda h: 10.0 + 2.0 * h ** 2                  # known order 2, limit 10
    t = gci(0.1, 0.15, 0.225, exact(0.1), exact(0.15), exact(0.225))
    assert abs(t['order'] - 2) < 1e-6 and abs(t['extrapolated'] - 10) < 1e-9, t
    assert gci(1, 2, 4, 12.0, 11.0, 10.8)['status'].startswith('DIVERGENT')
    print('self-test passed')
    print('solid-skin bracket, max U (mm), element size 1.0 / 1.25 / 1.6 mm:')
    print(' ', gci(1.0, 1.25, 1.6, 1.390, 1.394, 1.404))
    print('note: refinement ratios here are 1.25-1.28, below the 1.3 recommended by Celik et al.')
