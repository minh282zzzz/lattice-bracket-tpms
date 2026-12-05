# Local wall thickness of a TPMS sheet on one unit cell (Hildebrand & Ruegsegger 1997: largest inscribed sphere).
# Run:  abaqus python measure_wall_thickness.py          (needs numpy + scipy)
from __future__ import print_function, division
import numpy as np
from scipy import ndimage


def tpms(name, x, y, z):
    s, c = np.sin, np.cos
    if name == 'diamond':
        return s(x)*s(y)*s(z) + s(x)*c(y)*c(z) + c(x)*s(y)*c(z) + c(x)*c(y)*s(z)
    if name == 'gyroid':
        return s(x)*c(y) + s(y)*c(z) + s(z)*c(x)
    if name == 'schwarzp':
        return c(x) + c(y) + c(z)
    if name == 'iwp':
        return 2*(c(x)*c(y) + c(y)*c(z) + c(z)*c(x)) - (c(2*x) + c(2*y) + c(2*z))
    return (1.1*(s(2*x)*s(z)*c(y) + s(2*y)*s(x)*c(z) + s(2*z)*s(y)*c(x))
            - 0.2*(c(2*x)*c(2*y) + c(2*y)*c(2*z) + c(2*z)*c(2*x)) - 0.4*(c(2*x) + c(2*y) + c(2*z)))


def local_thickness(solid, h, pad):
    """Diameter of the largest inscribed sphere covering each solid voxel (periodic padding)."""
    s = np.pad(solid, pad, mode='wrap')
    d = ndimage.distance_transform_edt(s)          # voxels, centre to nearest void centre
    out = np.zeros(s.shape)
    top = int(np.ceil(d.max()))
    for r in range(1, top + 1):
        centres = d >= r
        if not centres.any():
            break
        covered = ndimage.distance_transform_edt(~centres) < r
        out[covered & s] = r
    core = tuple(slice(pad, -pad) for _ in range(3))
    # centre-to-centre distance r corresponds to a wall of about (2r - 1) voxels
    return (2.0 * out[core][solid] - 1.0) * h


def self_test():
    h = 0.05
    for n in (5, 8, 9, 19):                         # flat walls of known thickness n*h (even n reads one voxel low)
        w = np.zeros((40, 40, 40), bool)
        w[:, :, 10:10 + n] = True
        t = local_thickness(w, h, 12)
        assert abs(np.median(t) - n * h) <= h + 1e-9, (n * h, np.median(t))
        print('self-test flat wall %.2f mm -> %.2f mm' % (n * h, np.median(t)))


if __name__ == '__main__':
    self_test()
    L, N = 10.0, 160                                # h = 0.0625 mm
    h = L / N
    g = (np.arange(N) + 0.5) * 2 * np.pi / N
    X, Y, Z = np.meshgrid(g, g, g, indexing='ij')
    print('\nL = %.0f mm, h = %.4f mm (resolution +-%.3f mm)' % (L, h, h))
    print('%-9s %5s %8s %8s %12s %12s' % ('type', 'rho', 'median', 'p05', '<0.635 mm', '<1.143 mm'))
    for name in ('diamond', 'gyroid', 'schwarzp', 'iwp', 'splitp'):
        f = np.abs(tpms(name, X, Y, Z))
        for rho in (0.20, 0.24, 0.35, 0.50):
            solid = f <= np.percentile(f, 100 * rho)
            t = local_thickness(solid, h, 24)
            print('%-9s %5.2f %8.3f %8.3f %11.1f%% %11.1f%%' % (name, rho, np.median(t), np.percentile(t, 5),
                  100 * (t < 0.635).mean(), 100 * (t < 1.143).mean()))
