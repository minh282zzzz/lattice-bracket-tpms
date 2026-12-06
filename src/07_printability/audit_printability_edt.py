# -*- coding: utf-8 -*-
"""Final Cycle Phase 3: 3D Euclidean Printability & Powder-Drainage Audit across all 5 TPMS
at 20%, 35%, 50% + LPBF-compliant Graded Diamond (24%->36%), plus Gibson-Ashby Power-Law fit
for Split-P combined with existing Diamond/Gyroid/Schwarz-P/I-WP fits.
"""
from __future__ import print_function
import json
import math
import os
import numpy as np
from scipy import ndimage

PROJECT_ROOT = os.environ.get(
    'LATTICE_PROJECT_ROOT',
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
)
SKIN_DIR = os.path.join(PROJECT_ROOT, 'cycles', 'cycle_final_20261202', '03_Skin_Mesh')
OUT_DIR = os.path.join(PROJECT_ROOT, 'cycles', 'cycle_final_20261202', '06_Printability')
RVE_FIT_PATH = os.path.join(PROJECT_ROOT, 'cycle8_paper_demo', 'report_plots', 'rve_powerlaw_fits.json')
RVE_SWEEP_PATH = os.path.join(PROJECT_ROOT, 'rve_sweep', 'rve_sweep_summary.json')

CELL = 10.0
H = 0.45
K = 2.0 * math.pi / CELL
DENSITY_KG_MM3 = 4.43e-6
TYPES = ['diamond', 'gyroid', 'schwarzp', 'iwp', 'splitp']
DENSITIES = [0.20, 0.35, 0.50]

if not os.path.exists(OUT_DIR):
    os.makedirs(OUT_DIR)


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


def fit_splitp_powerlaw():
    fits = json.load(open(RVE_FIT_PATH))
    sw = json.load(open(RVE_SWEEP_PATH))
    E_s = sw['material']['E_s_MPa']
    sy_s = sw['material']['sigma_y_s_MPa']
    sp_rows = [r for r in sw['z_compression'] if r.get('type') == 'splitp']
    rhos = np.array([r['rho'] for r in sp_rows], dtype=np.float64)
    Es = np.array([r['E_star_MPa'] / E_s for r in sp_rows], dtype=np.float64)
    Sys = np.array([r['sigma_y_max'] / sy_s for r in sp_rows], dtype=np.float64)
    n_E, ln_CE = np.polyfit(np.log(rhos), np.log(Es), 1)
    n_s, ln_Cs = np.polyfit(np.log(rhos), np.log(Sys), 1)
    fits['splitp'] = {
        'C_E': round(float(np.exp(ln_CE)), 3),
        'n_E': round(float(n_E), 3),
        'C_s': round(float(np.exp(ln_Cs)), 3),
        'n_s': round(float(n_s), 3),
    }
    return fits


def measure_edt_and_void(inside, solid, inside_er2, inside_er1, rho_grid=None):
    void_cav = inside & (~solid)
    edt_bonded = ndimage.distance_transform_edt(~void_cav) * H
    mx = ndimage.maximum_filter(edt_bonded, size=3)
    ridge = solid & inside_er2 & (edt_bonded >= mx - 1e-6) & (edt_bonded > 0)
    wall_vals = 2.0 * edt_bonded[ridge]

    lbl_v, n_vc = ndimage.label(void_cav, structure=ndimage.generate_binary_structure(3, 1))
    vc_counts = np.bincount(lbl_v.ravel())[1:] if n_vc > 0 else np.array([0])
    main_v_share = float(vc_counts.max()) / max(int(void_cav.sum()), 1) if n_vc > 0 else 0.0

    edt_void = ndimage.distance_transform_edt(void_cav) * H
    vmx = ndimage.maximum_filter(edt_void, size=3)
    vridge = void_cav & inside_er1 & (edt_void >= vmx - 1e-6) & (edt_void > 0)
    void_diam = 2.0 * edt_void[vridge]

    res = {
        'kept_voxels': int(solid.sum()),
        'wall_ridge_voxels': int(ridge.sum()),
        'wall_min_mm': round(float(wall_vals.min()), 4) if len(wall_vals) else None,
        'wall_p10_mm': round(float(np.percentile(wall_vals, 10)), 4) if len(wall_vals) else None,
        'wall_median_mm': round(float(np.median(wall_vals)), 4) if len(wall_vals) else None,
        'wall_mean_mm': round(float(wall_vals.mean()), 4) if len(wall_vals) else None,
        'wall_frac_below_0_635': round(float((wall_vals < 0.635).mean()), 4) if len(wall_vals) else None,
        'void_voxels': int(void_cav.sum()),
        'void_components_6conn': int(n_vc),
        'void_largest_share_pct': round(100.0 * main_v_share, 4),
        'throat_min_mm': round(float(void_diam.min()), 4) if len(void_diam) else None,
        'throat_p05_mm': round(float(np.percentile(void_diam, 5)), 4) if len(void_diam) else None,
        'throat_median_mm': round(float(np.median(void_diam)), 4) if len(void_diam) else None,
    }
    if rho_grid is not None:
        for znm, zm in [('base_024', rho_grid <= 0.25), ('hot_036', rho_grid >= 0.35)]:
            sub_v = 2.0 * edt_bonded[ridge & zm]
            res[znm] = {
                'wall_median_mm': round(float(np.median(sub_v)), 4) if len(sub_v) else None,
                'wall_p10_mm': round(float(np.percentile(sub_v, 10)), 4) if len(sub_v) else None,
                'frac_below_0_635': round(float((sub_v < 0.635).mean()), 4) if len(sub_v) else None,
            }
    return res


def main():
    fits = fit_splitp_powerlaw()
    ctet = np.load(os.path.join(SKIN_DIR, 'core_tets.npy'))
    lo = ctet.reshape(-1, 3).min(0) - H
    ny_half = int(math.ceil((max(abs(ctet[..., 1].min()), ctet[..., 1].max()) + H) / H))
    lo[1] = -ny_half * H
    n = np.ceil((ctet.reshape(-1, 3).max(0) + H - lo) / H).astype(int)
    n[1] = 2 * ny_half

    inside = np.zeros(n, dtype=bool)
    for t_tet in ctet:
        a = np.clip(np.floor((t_tet.min(0) - lo) / H - 0.5).astype(int), 0, n)
        b = np.clip(np.ceil((t_tet.max(0) - lo) / H - 0.5).astype(int) + 1, 0, n)
        if (b <= a).any():
            continue
        Tm = np.array([t_tet[1] - t_tet[0], t_tet[2] - t_tet[0], t_tet[3] - t_tet[0]]).T
        if abs(np.linalg.det(Tm)) < 1e-12:
            continue
        gr = np.stack(np.meshgrid(*[lo[d] + (np.arange(a[d], b[d]) + 0.5) * H for d in range(3)], indexing='ij'), -1)
        q = (gr - t_tet[0]).dot(np.linalg.inv(Tm).T)
        inside[a[0]:b[0], a[1]:b[1], a[2]:b[2]] |= (q >= -1e-6).all(-1) & (q.sum(-1) <= 1.0 + 1e-6)

    inside_er1 = ndimage.binary_erosion(inside, iterations=1)
    inside_er2 = ndimage.binary_erosion(inside, iterations=2)
    xc = lo[0] + (np.arange(n[0]) + 0.5) * H
    yc = lo[1] + (np.arange(n[1]) + 0.5) * H
    zc = lo[2] + (np.arange(n[2]) + 0.5) * H
    ii, jj, kk = np.where(inside)
    px, py, pz = xc[ii], yc[jj], zc[kk]

    n_shape = (int(n[0]) + 1, int(n[1]) + 1, int(n[2]) + 1)
    inside_pad = np.pad(inside.astype(np.int8), 1, mode='constant', constant_values=0)
    corner_inc_inside = np.zeros(n_shape, dtype=np.int8)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                corner_inc_inside += inside_pad[1 - dx:int(n[0]) + 2 - dx, 1 - dy:int(n[1]) + 2 - dy, 1 - dz:int(n[2]) + 2 - dz]
    is_bnd = corner_inc_inside < 8
    b_i, b_j, b_k = np.nonzero(is_bnd)
    n_idx = np.repeat(np.arange(len(b_i), dtype=np.int64), 8)

    def anchored(s_raw):
        lbl, nc = ndimage.label(s_raw, structure=ndimage.generate_binary_structure(3, 1))
        if nc == 0:
            return s_raw
        cnts = np.bincount(lbl.ravel())
        lbl_pad = np.pad(lbl, 1, mode='constant', constant_values=0)
        inc_cids = np.column_stack([
            lbl_pad[b_i + 1 - dx, b_j + 1 - dy, b_k + 1 - dz]
            for dx in (0, 1) for dy in (0, 1) for dz in (0, 1)
        ]).ravel()
        nz = inc_cids > 0
        pairs = inc_cids[nz] * np.int64(len(b_i)) + n_idx[nz]
        ucids = np.unique(pairs) // np.int64(len(b_i))
        acnt = np.zeros(nc + 1, dtype=np.int64)
        np.add.at(acnt, ucids, 1)
        keep_c = np.where((cnts >= 20) & (acnt >= 3))[0]
        km = np.zeros(nc + 1, dtype=bool)
        km[keep_c[keep_c > 0]] = True
        return km[lbl]

    rng = np.random.RandomState(0).uniform(0.0, 2.0 * math.pi, (3, 400000))
    audit = {'rve_powerlaw_fits_all5': fits, 'cases': {}}
    for tname in TYPES:
        f_ref = np.sort(np.abs(eval_tpms(tname, rng[0], rng[1], rng[2])))
        fv = np.abs(eval_tpms(tname, K * px, K * py, K * pz))
        for rho in DENSITIES:
            th = f_ref[int(round(rho * (len(f_ref) - 1)))]
            raw = fv <= th
            s_raw = np.zeros(n, dtype=bool)
            s_raw[ii[raw], jj[raw], kk[raw]] = True
            s_anc = anchored(s_raw)
            key = '%s_r%02d' % (tname, int(round(rho * 100)))
            audit['cases'][key] = measure_edt_and_void(inside, s_anc, inside_er2, inside_er1)
            print('%-16s | wall med=%.3f p10=%.3f <0.635=%.1f%% | void main=%.2f%% throat p05=%.3f' % (
                key,
                audit['cases'][key]['wall_median_mm'] or 0.0,
                audit['cases'][key]['wall_p10_mm'] or 0.0,
                100.0 * (audit['cases'][key]['wall_frac_below_0_635'] or 0.0),
                audit['cases'][key]['void_largest_share_pct'],
                audit['cases'][key]['throat_p05_mm'] or 0.0,
            ))

    # Graded Diamond 24->36
    f_ref_d = np.sort(np.abs(eval_tpms('diamond', rng[0], rng[1], rng[2])))
    fv_d = np.abs(eval_tpms('diamond', K * px, K * py, K * pz))
    w_hot = smooth_box_weight(px, pz, 100.0, 121.0, 22.0, 75.0, 2.0)
    rho_gr = np.clip(0.24 + w_hot * (0.36 - 0.24), 0.24, 0.36)
    th_gr = f_ref_d[np.clip((rho_gr * (len(f_ref_d) - 1)).astype(int), 0, len(f_ref_d) - 1)]
    raw_gr = fv_d <= th_gr
    s_gr = np.zeros(n, dtype=bool)
    s_gr[ii[raw_gr], jj[raw_gr], kk[raw_gr]] = True
    s_gr_anc = anchored(s_gr)
    rho_grid = np.zeros(n, dtype=np.float32)
    rho_grid[ii, jj, kk] = rho_gr
    audit['cases']['diamond_graded_24_36'] = measure_edt_and_void(inside, s_gr_anc, inside_er2, inside_er1, rho_grid=rho_grid)
    json.dump(audit, open(os.path.join(OUT_DIR, 'final_printability.json'), 'w'), indent=2)
    print('Wrote final_printability.json!')


if __name__ == '__main__':
    main()
