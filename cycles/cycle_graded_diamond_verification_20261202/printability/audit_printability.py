# -*- coding: utf-8 -*-
"""Section 8 Printability Audit:
Computes actual 3D Euclidean surface-to-surface wall thickness (3D EDT + local thickness
on solid voxel mask) per zone (base 0.20, mid 0.24, hot 0.36) and 3D void connectivity /
powder-drainage minimum throat diameter (EDT on void mask inside cavity), plus evaluates
rho_base = 0.20 -> 0.24 mass penalty.
"""
from __future__ import print_function
import json
import math
import os
import numpy as np
from scipy import ndimage

SKIN_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond_verification_20261202\p1_skin_mesh\skin_v2_compact'
OUT_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond_verification_20261202\printability'
CELL = 10.0
K = 2.0 * math.pi / CELL
DENSITY_KG_MM3 = 4.43e-6


def tpms_diamond(x, y, z):
    sx, cx = np.sin(x), np.cos(x)
    sy, cy = np.sin(y), np.cos(y)
    sz, cz = np.sin(z), np.cos(z)
    return sx * sy * sz + sx * cy * cz + cx * sy * cz + cx * cy * sz


def smooth_box_weight(px, pz, xmin, xmax, zmin, zmax, blend=2.0):
    dx = np.maximum(np.maximum(xmin - px, px - xmax), 0.0)
    dz = np.maximum(np.maximum(zmin - pz, pz - zmax), 0.0)
    d_out = np.sqrt(dx * dx + dz * dz)
    dx_in = np.minimum(px - xmin, xmax - px)
    dz_in = np.minimum(pz - zmin, zmax - pz)
    d_in = np.minimum(dx_in, dz_in)
    signed_dist = np.where(d_out > 0.0, d_out, -d_in)
    u = np.clip((0.5 * blend - signed_dist) / max(blend, 1e-6), 0.0, 1.0)
    return 0.5 - 0.5 * np.cos(math.pi * u)


def graded_rho(px, pz, rho_base=0.20, rho_mid=0.24, rho_hot=0.36):
    w_hot = smooth_box_weight(px, pz, 100.0, 121.0, 22.0, 75.0, 2.0)
    w_base = smooth_box_weight(px, pz, -10.0, 60.0, -10.0, 35.0, 2.0)
    rho = rho_mid + w_hot * (rho_hot - rho_mid) + w_base * (rho_base - rho_mid)
    return np.clip(rho, min(rho_base, rho_mid, rho_hot), max(rho_base, rho_mid, rho_hot))


def threshold_from_rho(rho_arr):
    rng = np.random.RandomState(0).uniform(0.0, 2.0 * math.pi, (3, 400000))
    f_ref = np.sort(np.abs(tpms_diamond(rng[0], rng[1], rng[2])))
    idx = np.clip((rho_arr * (len(f_ref) - 1)).astype(int), 0, len(f_ref) - 1)
    return f_ref[idx]


def build_masks(h_mm, rho_base=0.20):
    ctet = np.load(os.path.join(SKIN_DIR, 'core_tets.npy'))
    lo = ctet.reshape(-1, 3).min(0) - h_mm
    ny_half = int(math.ceil((max(abs(ctet[..., 1].min()), ctet[..., 1].max()) + h_mm) / h_mm))
    lo[1] = -ny_half * h_mm
    n = np.ceil((ctet.reshape(-1, 3).max(0) + h_mm - lo) / h_mm).astype(int)
    n[1] = 2 * ny_half

    inside = np.zeros(n, dtype=bool)
    for t_tet in ctet:
        a = np.clip(np.floor((t_tet.min(0) - lo) / h_mm - 0.5).astype(int), 0, n)
        b = np.clip(np.ceil((t_tet.max(0) - lo) / h_mm - 0.5).astype(int) + 1, 0, n)
        if (b <= a).any():
            continue
        Tm = np.array([t_tet[1] - t_tet[0], t_tet[2] - t_tet[0], t_tet[3] - t_tet[0]]).T
        if abs(np.linalg.det(Tm)) < 1e-12:
            continue
        gr = np.stack(np.meshgrid(*[lo[d] + (np.arange(a[d], b[d]) + 0.5) * h_mm for d in range(3)], indexing='ij'), -1)
        q = (gr - t_tet[0]).dot(np.linalg.inv(Tm).T)
        inside[a[0]:b[0], a[1]:b[1], a[2]:b[2]] |= (q >= -1e-6).all(-1) & (q.sum(-1) <= 1.0 + 1e-6)

    xc = lo[0] + (np.arange(n[0]) + 0.5) * h_mm
    yc = lo[1] + (np.arange(n[1]) + 0.5) * h_mm
    zc = lo[2] + (np.arange(n[2]) + 0.5) * h_mm
    ii, jj, kk = np.where(inside)
    px, py, pz = xc[ii], yc[jj], zc[kk]

    rho_v = graded_rho(px, pz, rho_base=rho_base)
    th_v = threshold_from_rho(rho_v)
    f_v = np.abs(tpms_diamond(K * px, K * py, K * pz))
    raw = f_v <= th_v

    solid = np.zeros(n, dtype=bool)
    solid[ii[raw], jj[raw], kk[raw]] = True
    lbl, n_c = ndimage.label(solid, structure=ndimage.generate_binary_structure(3, 1))
    if n_c > 1:
        cnt = np.bincount(lbl.ravel())[1:]
        solid = (lbl == (int(np.argmax(cnt)) + 1))

    rho_grid = np.zeros(n, dtype=np.float32)
    rho_grid[ii, jj, kk] = rho_v
    return inside, solid, rho_grid, xc, yc, zc


def local_thickness_stats(inside, solid, rho_grid, h_mm):
    # True 3D EDT on solid inside cavity (treat outside-cavity skin boundary as solid wall? No: measure pure solid EDT!)
    # Notice: where solid touches !inside (skin wall), skin itself is >= 1.5 mm thick, so treating !inside as solid avoids
    # artificial thin-wall underestimation at the skin-bonded edge! Let's report BOTH pure-solid EDT and bonded-with-skin EDT
    # on interior solid voxels (at least 1 step inside cavity or using 2*EDT on solid|~inside).
    void_cav = inside & (~solid)
    # Distance to void (from solid) gives half wall thickness at medial axis:
    edt_bonded = ndimage.distance_transform_edt(~void_cav) * h_mm
    edt_pure = ndimage.distance_transform_edt(solid) * h_mm

    # Medial ridge = local maxima of EDT along any 26-neighbor direction or within 1 voxel of skeleton/ridge
    # Use 3x3x3 max filter to find local ridge voxels on interior solid voxels (where all 6 neighbors are inside cavity)
    int_solid = solid & ndimage.binary_erosion(inside, iterations=2)
    mx = ndimage.maximum_filter(edt_bonded, size=3)
    ridge = int_solid & (edt_bonded >= mx - 1e-6) & (edt_bonded > 0)

    zones = {
        'base_020': (rho_grid < 0.21),
        'mid_024': (rho_grid >= 0.23) & (rho_grid <= 0.25),
        'hot_036': (rho_grid > 0.35),
        'all_interior': np.ones_like(solid, dtype=bool),
    }
    res_zones = {}
    for zname, zmask in zones.items():
        rm = ridge & zmask
        vals = 2.0 * edt_bonded[rm]
        vals_pure = 2.0 * edt_pure[rm]
        res_zones[zname] = {
            'ridge_voxels': int(rm.sum()),
            'ridge_thick_bonded_min_mm': round(float(vals.min()), 4) if len(vals) else None,
            'ridge_thick_bonded_p10_mm': round(float(np.percentile(vals, 10)), 4) if len(vals) else None,
            'ridge_thick_bonded_median_mm': round(float(np.median(vals)), 4) if len(vals) else None,
            'ridge_thick_bonded_mean_mm': round(float(vals.mean()), 4) if len(vals) else None,
            'ridge_thick_pure_median_mm': round(float(np.median(vals_pure)), 4) if len(vals_pure) else None,
            'frac_below_0_635_mm': round(float((vals < 0.635).mean()), 4) if len(vals) else None,
            'frac_below_0_500_mm': round(float((vals < 0.500).mean()), 4) if len(vals) else None,
        }

    # Void / powder-drainage audit: 6-connected void components inside cavity
    lbl_v, n_vc = ndimage.label(void_cav, structure=ndimage.generate_binary_structure(3, 1))
    vc_counts = np.bincount(lbl_v.ravel())[1:] if n_vc > 0 else np.array([0])
    main_v_share = float(vc_counts.max()) / max(int(void_cav.sum()), 1) if n_vc > 0 else 0.0
    edt_void = ndimage.distance_transform_edt(void_cav) * h_mm
    void_mx = ndimage.maximum_filter(edt_void, size=3)
    void_int = void_cav & ndimage.binary_erosion(inside, iterations=1)
    void_ridge = void_int & (edt_void >= void_mx - 1e-6) & (edt_void > 0)
    void_diam = 2.0 * edt_void[void_ridge]

    return {
        'h_mm': h_mm,
        'kept_voxels': int(solid.sum()),
        'lattice_mass_g': round(float(solid.sum()) * (h_mm ** 3) * DENSITY_KG_MM3 * 1000.0, 3),
        'wall_thickness_zones': res_zones,
        'powder_drainage_void': {
            'total_void_voxels': int(void_cav.sum()),
            'void_components_6conn': int(n_vc),
            'largest_void_share_pct': round(100.0 * main_v_share, 4),
            'largest_5_components_vox': sorted([int(x) for x in vc_counts], reverse=True)[:5],
            'channel_diam_min_mm': round(float(void_diam.min()), 4) if len(void_diam) else None,
            'channel_diam_p05_mm': round(float(np.percentile(void_diam, 5)), 4) if len(void_diam) else None,
            'channel_diam_median_mm': round(float(np.median(void_diam)), 4) if len(void_diam) else None,
        },
    }


def main():
    if not os.path.exists(OUT_DIR):
        os.makedirs(OUT_DIR)
    out = {}
    for label, h, rb in [('h045_rhoBase020', 0.45, 0.20), ('h035_rhoBase020', 0.35, 0.20), ('h045_rhoBase024', 0.45, 0.24)]:
        inside, solid, rho_g, xc, yc, zc = build_masks(h, rho_base=rb)
        out[label] = local_thickness_stats(inside, solid, rho_g, h)
        print(label, '-> mass_g=%.3f | void_comp=%d (main=%.4f%%) | base_med=%.4f mid_med=%.4f hot_med=%.4f mm' % (
            out[label]['lattice_mass_g'],
            out[label]['powder_drainage_void']['void_components_6conn'],
            out[label]['powder_drainage_void']['largest_void_share_pct'],
            out[label]['wall_thickness_zones']['base_020']['ridge_thick_bonded_median_mm'] or 0.0,
            out[label]['wall_thickness_zones']['mid_024']['ridge_thick_bonded_median_mm'] or 0.0,
            out[label]['wall_thickness_zones']['hot_036']['ridge_thick_bonded_median_mm'] or 0.0,
        ))
    json.dump(out, open(os.path.join(OUT_DIR, 'printability_audit.json'), 'w'), indent=2)


if __name__ == '__main__':
    main()
