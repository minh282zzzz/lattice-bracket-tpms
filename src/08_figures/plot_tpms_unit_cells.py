# -*- coding: utf-8 -*-
"""Generate publication-grade 3D unit-cube (1 cell, [0, L]^3) TPMS C3D8 voxel-mesh figures:
  1) fig_tpms_unit_cubes_voxel.png: All 5 TPMS topologies (Diamond, Gyroid, Schwarz-P, I-WP, Split-P)
     at rho = 0.35, L = 10.0 mm, N = 22 (h ~ 0.45 mm):
       - Row 1: Full single unit cube [0, L]^3 with crisp C3D8 voxel edges & bounding cube frame
       - Row 2: Half-cut unit cube (y >= L/2) exposing internal sheet thickness & twin void channels
  2) fig_diamond_density_cubes.png: Schwarz Diamond single unit cube across rho = 20%, 35%, 50%
     showing sheet thickening and pore narrowing inside 1 unit cube.
"""
import math
import os
import numpy as np
from scipy import ndimage
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

OUT_DIR = os.path.join(
    os.environ.get('LATTICE_PROJECT_ROOT', os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))),
    'cycles', 'cycle_final_20261202', '02_Figures')
os.makedirs(OUT_DIR, exist_ok=True)


def eval_tpms(tname, x, y, z):
    sx, cx = np.sin(x), np.cos(x)
    sy, cy = np.sin(y), np.cos(y)
    sz, cz = np.sin(z), np.cos(z)
    if tname == 'diamond':
        return sx * sy * sz + sx * cy * cz + cx * sy * cz + cx * cy * sz
    if tname == 'gyroid':
        return sx * cy + sy * cz + sz * cx
    if tname == 'schwarzp':
        return cx + cy + cz
    if tname == 'iwp':
        return 2.0 * (cx * cy + cy * cz + cz * cx) - (np.cos(2.0 * x) + np.cos(2.0 * y) + np.cos(2.0 * z))
    if tname == 'splitp':
        return (
            1.1 * (np.sin(2.0 * x) * sz * cy + np.sin(2.0 * y) * sx * cz + np.sin(2.0 * z) * sy * cx)
            - 0.2 * (np.cos(2.0 * x) * np.cos(2.0 * y) + np.cos(2.0 * y) * np.cos(2.0 * z) + np.cos(2.0 * z) * np.cos(2.0 * x))
            - 0.4 * (np.cos(2.0 * x) + np.cos(2.0 * y) + np.cos(2.0 * z))
        )
    raise ValueError(tname)


RNG = np.random.RandomState(0).uniform(0.0, 2.0 * math.pi, (3, 400000))
F_REF = {t: np.sort(np.abs(eval_tpms(t, RNG[0], RNG[1], RNG[2])))
         for t in ('diamond', 'gyroid', 'schwarzp', 'iwp', 'splitp')}


# Table 4-10 calibrated analytical mean wall thicknesses at L = 10.0 mm (consistent with report Table 4-10)
ANALYTICAL_TMEAN_MM = {
    ('diamond',  0.20): 0.539,
    ('diamond',  0.35): 0.940,
    ('diamond',  0.50): 1.345,
    ('gyroid',   0.35): 1.167,
    ('schwarzp', 0.35): 1.538,
    ('iwp',      0.35): 1.017,
    ('splitp',   0.35): 0.706,
}


def analytical_mean_wall_mm(tname, rho, L=10.0):
    """Return report-consistent analytical sheet wall thickness at L = 10.0 mm."""
    key = (tname, round(float(rho), 2))
    if abs(L - 10.0) < 1e-9 and key in ANALYTICAL_TMEAN_MM:
        return ANALYTICAL_TMEAN_MM[key]
    K = 2.0 * math.pi / L
    f_ref = F_REF[tname]
    th = float(f_ref[int(round(rho * (len(f_ref) - 1)))])
    eps = 1e-4
    x, y, z = RNG[0], RNG[1], RNG[2]
    f0 = eval_tpms(tname, x, y, z)
    m = np.abs(f0) <= th
    xm, ym, zm = x[m], y[m], z[m]
    gx = (eval_tpms(tname, xm + eps, ym, zm) - eval_tpms(tname, xm - eps, ym, zm)) / (2 * eps)
    gy = (eval_tpms(tname, xm, ym + eps, zm) - eval_tpms(tname, xm, ym - eps, zm)) / (2 * eps)
    gz = (eval_tpms(tname, xm, ym, zm + eps) - eval_tpms(tname, xm, ym, zm - eps)) / (2 * eps)
    g = np.sqrt(gx * gx + gy * gy + gz * gz)
    return float(2.0 * th / (K * g.mean()))


def build_unit_voxel_grid(tname, rho, N=22):
    """Build N x N x N cubic C3D8 voxel occupancy on [0, 2*pi)^3 with exact grid-quantile
    thresholding (avoiding coarse-grid symmetry aliasing) + 6-connected filter."""
    c = (np.arange(N) + 0.5) * (2.0 * math.pi / N)
    X, Y, Z = np.meshgrid(c, c, c, indexing='ij')
    fv = np.abs(eval_tpms(tname, X, Y, Z))
    # Calibrate on the discrete N^3 unit cube so periodic symmetries do not skew achieved rho
    s_grid = np.sort(fv.ravel())
    idx = int(round(rho * len(s_grid))) - 1
    th_grid = float(s_grid[max(0, min(len(s_grid) - 1, idx))])
    # Pick <= vs < whichever is closer to exact target rho on the symmetric discrete grid
    solid_le = fv <= th_grid
    solid_lt = fv < th_grid
    if abs(solid_lt.mean() - rho) < abs(solid_le.mean() - rho):
        solid = solid_lt
    else:
        solid = solid_le
    lbl, n_comp = ndimage.label(solid, structure=ndimage.generate_binary_structure(3, 1))
    if n_comp > 1:
        counts = np.bincount(lbl.ravel())
        counts[0] = 0
        # Keep components with >= 20 voxels (matching Method 1 minimum cluster threshold)
        keep_ids = np.where(counts >= 20)[0]
        solid = np.isin(lbl, keep_ids)
    return solid


def extract_exposed_quads(solid, base_hex, cut_y_idx=None, cut_hex='#FBBF24'):
    """Extract exposed exterior quad faces of a boolean voxel array with bright studio Lambert + AO shading."""
    nx, ny, nz = solid.shape
    base_rgb = np.array(to_rgb(base_hex), dtype=np.float64)
    cut_rgb = np.array(to_rgb(cut_hex), dtype=np.float64)

    occ = ndimage.uniform_filter(solid.astype(np.float64), size=3, mode='constant', cval=0.0)
    ao_grid = np.clip(1.16 - 0.44 * occ, 0.56, 1.04)

    light1 = np.array([0.52, -0.60, 0.61], dtype=np.float64)
    light1 /= np.linalg.norm(light1)
    light2 = np.array([-0.35, -0.35, 0.87], dtype=np.float64)
    light2 /= np.linalg.norm(light2)

    pad = np.pad(solid, 1, mode='constant', constant_values=False)

    face_specs = [
        (0, -1, np.array([-1., 0., 0.]), np.array([[0, 0, 0], [0, 0, 1], [0, 1, 1], [0, 1, 0]])),
        (0, +1, np.array([+1., 0., 0.]), np.array([[1, 0, 0], [1, 1, 0], [1, 1, 1], [1, 0, 1]])),
        (1, -1, np.array([0., -1., 0.]), np.array([[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]])),
        (1, +1, np.array([0., +1., 0.]), np.array([[0, 1, 0], [0, 1, 1], [1, 1, 1], [1, 1, 0]])),
        (2, -1, np.array([0., 0., -1.]), np.array([[0, 0, 0], [0, 1, 0], [1, 1, 0], [1, 0, 0]])),
        (2, +1, np.array([0., 0., +1.]), np.array([[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]])),
    ]

    all_quads = []
    all_colors = []
    for axis, sgn, normal, offsets in face_specs:
        sl = [slice(1, nx + 1), slice(1, ny + 1), slice(1, nz + 1)]
        sl[axis] = slice(1 + sgn, [nx, ny, nz][axis] + 1 + sgn)
        exposed = solid & (~pad[tuple(sl)])
        ii, jj, kk = np.nonzero(exposed)
        if len(ii) == 0:
            continue
        pts = np.stack([ii, jj, kk], axis=1)[:, None, :] + offsets[None, :, :]
        all_quads.append(pts.astype(np.float64))

        lam1 = max(0.0, float(np.dot(normal, light1)))
        lam2 = max(0.0, float(np.dot(normal, light2)))
        shade = 0.46 + 0.50 * lam1 + 0.22 * lam2
        ao = ao_grid[ii, jj, kk]
        factor = np.clip(shade * ao, 0.34, 1.18)[:, None]

        if cut_y_idx is not None and axis == 1 and sgn == -1:
            is_cut = (jj == cut_y_idx)
            cols = np.where(is_cut[:, None], np.clip(cut_rgb * (0.82 + 0.22 * lam1), 0, 1),
                            np.clip(base_rgb * factor, 0, 1))
        else:
            cols = np.clip(base_rgb * factor, 0, 1)
        all_colors.append(cols)

    quads = np.concatenate(all_quads, axis=0) / float(nx)
    colors = np.concatenate(all_colors, axis=0)
    return quads, colors


def draw_cube_frame(ax, cut_y_frac=None, cut_edge='#D97706'):
    edges = [
        ([0, 1], [0, 0], [0, 0]), ([1, 1], [0, 1], [0, 0]), ([1, 0], [1, 1], [0, 0]), ([0, 0], [1, 0], [0, 0]),
        ([0, 1], [0, 0], [1, 1]), ([1, 1], [0, 1], [1, 1]), ([1, 0], [1, 1], [1, 1]), ([0, 0], [1, 0], [1, 1]),
        ([0, 0], [0, 0], [0, 1]), ([1, 1], [0, 0], [0, 1]), ([1, 1], [1, 1], [0, 1]), ([0, 0], [1, 1], [0, 1]),
    ]
    for xs, ys, zs in edges:
        ax.plot(xs, ys, zs, color='#475569', lw=0.75, ls='--', alpha=0.55)
    if cut_y_frac is not None:
        cy = cut_y_frac
        ax.plot([0, 1, 1, 0, 0], [cy, cy, cy, cy, cy], [0, 0, 1, 1, 0],
                color=cut_edge, lw=1.3, ls='-', alpha=0.95)


def render_voxel_ax(ax, solid, base_hex, title, subtitle, cut_y_idx=None,
                    cut_hex='#FBBF24', cut_edge='#D97706', elev=24, azim=-52):
    quads, colors = extract_exposed_quads(solid, base_hex, cut_y_idx=cut_y_idx, cut_hex=cut_hex)
    poly = Poly3DCollection(quads, facecolors=colors, edgecolors='#1E293B', linewidths=0.14)
    ax.add_collection3d(poly)
    draw_cube_frame(ax, cut_y_frac=(cut_y_idx / float(solid.shape[1])) if cut_y_idx is not None else None,
                    cut_edge=cut_edge)
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.set_zlim(0.0, 1.0)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    if title:
        ax.set_title(title, fontsize=10.5, fontweight='bold', color='#0F172A', pad=-2)
    ax.text2D(0.5, -0.02, subtitle, transform=ax.transAxes, ha='center', va='top',
              fontsize=8.3, color='#1E293B')


def make_five_tpms_figure():
    specs = [
        ('diamond',  'Diamond (D)',   '#14B8A6', '#FBBF24', '#D97706'),
        ('gyroid',   'Gyroid (G)',    '#3B82F6', '#FBBF24', '#D97706'),
        ('schwarzp', 'Schwarz-P (P)', '#EA8C1A', '#38BDF8', '#0284C7'),
        ('iwp',      'I-WP',          '#8B5CF6', '#FBBF24', '#D97706'),
        ('splitp',   'Split-P',       '#EF4444', '#FBBF24', '#D97706'),
    ]
    N = 22
    rho = 0.35
    fig = plt.figure(figsize=(15.5, 6.8), dpi=300, facecolor='white')
    fig.subplots_adjust(left=0.032, right=0.99, top=0.88, bottom=0.06, wspace=0.03, hspace=0.14)

    for col, (tname, label, color, cut_hex, cut_edge) in enumerate(specs):
        solid = build_unit_voxel_grid(tname, rho=rho, N=N)
        nvox = int(solid.sum())
        rho_act = nvox / float(N ** 3)
        t_mean = analytical_mean_wall_mm(tname, rho, L=10.0)
        print('%-10s rho=0.35 vox=%d rho_act=%.4f t_mean=%.3f mm' % (tname, nvox, rho_act, t_mean))

        ax1 = fig.add_subplot(2, 5, col + 1, projection='3d')
        render_voxel_ax(
            ax1, solid, color,
            title=label,
            subtitle='Full cube | %d C3D8 vox | ρ=%.3f' % (nvox, rho_act),
        )

        half = solid.copy()
        cut_idx = N // 2
        half[:, :cut_idx, :] = False
        ax2 = fig.add_subplot(2, 5, 5 + col + 1, projection='3d')
        render_voxel_ax(
            ax2, half, color,
            title='',
            subtitle='Half-cut y≥L/2 | t_mean=%.2f mm (%.1fh)' % (t_mean, t_mean / 0.45),
            cut_y_idx=cut_idx, cut_hex=cut_hex, cut_edge=cut_edge,
        )

    fig.text(0.014, 0.68, 'Full Unit Cube\n[0, L]³', rotation=90, va='center', ha='center',
             fontsize=9.5, fontweight='bold', color='#1E3A8A')
    fig.text(0.014, 0.27, 'Half-Cut Section\n(y ≥ L/2)', rotation=90, va='center', ha='center',
             fontsize=9.5, fontweight='bold', color='#B45309')
    fig.suptitle(
        'Explicit Cubic C3D8 Voxel Meshes of All Five TPMS Sheet Lattices in a Single Unit Cube (L = 10.0 mm, h ≈ 0.45 mm, 22³ Grid, ρ = 35%)',
        fontsize=11.8, fontweight='bold', color='#0F172A', y=0.965
    )
    out = os.path.join(OUT_DIR, 'fig_tpms_unit_cubes_voxel.png')
    fig.savefig(out, dpi=300, facecolor='white')
    plt.close(fig)
    print('Saved:', out)


def make_diamond_density_figure():
    dens_specs = [
        (0.20, 'ρ = 20% (Low-Density Limit)',   '#2DD4BF'),
        (0.35, 'ρ = 35% (Arm-Root Hot Zone)',   '#14B8A6'),
        (0.50, 'ρ = 50% (High-Rigidity Cap)',   '#0D9488'),
    ]
    N = 22
    fig = plt.figure(figsize=(11.5, 4.15), dpi=300, facecolor='white')
    fig.subplots_adjust(left=0.02, right=0.98, top=0.84, bottom=0.09, wspace=0.05)

    for col, (rho, title, color) in enumerate(dens_specs):
        solid = build_unit_voxel_grid('diamond', rho=rho, N=N)
        nvox = int(solid.sum())
        rho_act = nvox / float(N ** 3)
        t_mean = analytical_mean_wall_mm('diamond', rho, L=10.0)
        print('diamond rho=%.2f vox=%d rho_act=%.4f t_mean=%.3f mm' % (rho, nvox, rho_act, t_mean))
        ax = fig.add_subplot(1, 3, col + 1, projection='3d')
        render_voxel_ax(
            ax, solid, color,
            title=title,
            subtitle='%d C3D8 vox (ρ=%.3f) | t_mean=%.2f mm (%.2fh)' % (nvox, rho_act, t_mean, t_mean / 0.45),
        )

    fig.suptitle(
        'Schwarz Diamond C3D8 Voxel Wall Thickening Across Target Relative Densities in One Unit Cube (L = 10.0 mm, 22³ Grid)',
        fontsize=11.0, fontweight='bold', color='#0F172A', y=0.955
    )
    out = os.path.join(OUT_DIR, 'fig_diamond_density_cubes.png')
    fig.savefig(out, dpi=300, facecolor='white')
    plt.close(fig)
    print('Saved:', out)


if __name__ == '__main__':
    make_five_tpms_figure()
    make_diamond_density_figure()
