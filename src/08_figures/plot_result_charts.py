# -*- coding: utf-8 -*-
"""Final Cycle Phase 3: Generate 5 publication-quality (300 DPI) matplotlib charts
summarizing Tier-1, Tier-2, RVE power-laws, Ring-Fix, Printability, and Shear Locking.
"""
from __future__ import print_function
import json
import math
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = os.path.join(
    os.environ.get('LATTICE_PROJECT_ROOT', os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))),
    'cycles', 'cycle_final_20261202')
FIG_DIR = os.path.join(ROOT, '02_Figures')
T1_DIR = os.path.join(ROOT, '04_Simulations_Tier1')
T2_DIR = os.path.join(ROOT, '05_Verification_Tier2')
PR_DIR = os.path.join(ROOT, '06_Printability')

if not os.path.exists(FIG_DIR):
    os.makedirs(FIG_DIR)

plt.rcParams.update({
    'font.size': 9.5,
    'axes.titlesize': 10.5,
    'axes.titleweight': 'bold',
    'axes.labelsize': 9.5,
    'legend.fontsize': 8.0,
    'xtick.labelsize': 8.5,
    'ytick.labelsize': 8.5,
    'figure.facecolor': 'white',
    'axes.grid': True,
    'grid.linestyle': ':',
    'grid.alpha': 0.55,
})

STYLE = {
    'diamond':  ('#0F766E', 'o', 'Diamond'),
    'gyroid':   ('#2563EB', 's', 'Gyroid'),
    'schwarzp': ('#D97706', '^', 'Schwarz-P'),
    'iwp':      ('#7C3AED', 'D', 'I-WP'),
    'splitp':   ('#DC2626', 'v', 'Split-P'),
}


def load_all():
    t1_sum = {r['job']: r for r in json.load(open(os.path.join(T1_DIR, 'tier1_summary.json')))}
    t1_man = json.load(open(os.path.join(T1_DIR, 'tier1_manifest.json')))
    pr = json.load(open(os.path.join(PR_DIR, 'final_printability.json')))
    tw = json.load(open(os.path.join(T2_DIR, 'thinwall_bench_results.json')))
    sub = json.load(open(os.path.join(T2_DIR, 'tier2_submodel_summary.json')))
    h035_path = os.path.join(T2_DIR, 'tier2_h035_log.json')
    h035 = json.load(open(h035_path)) if os.path.exists(h035_path) else []
    return t1_sum, t1_man, pr, tw, sub, h035


def chart1_sf_vs_density(t1_sum):
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.9), dpi=300)
    rhos = [20, 35, 50]

    # Panel (a): Lattice SF_p99.9 (solid) & Whole-part SF_raw (dashed)
    ax = axes[0]
    for tname, (col, mk, lbl) in STYLE.items():
        xs, y_p999, y_raw = [], [], []
        for r in rhos:
            rec = t1_sum.get('final_%s_r%02d' % (tname, r))
            if not rec or not rec.get('odb_meta', {}).get('completed'):
                continue
            xs.append(r)
            y_p999.append(rec['stress_and_sf']['LATTICE-1']['SF_p999'])
            y_raw.append(min(rec['stress_and_sf']['LATTICE-1']['SF_raw'], rec['stress_and_sf']['SKIN-1']['SF_raw']))
        ax.plot(xs, y_p999, color=col, marker=mk, lw=2.0, ms=6, label='%s (Lat $SF_{p99.9}$)' % lbl)
        ax.plot(xs, y_raw, color=col, marker=mk, lw=1.2, ls='--', ms=4.5, alpha=0.8)

    # Graded & Iso-mass stars at effective rho = 26.1%
    gr = t1_sum['final_diamond_graded_24_36']
    un = t1_sum['final_diamond_unif_isomass']
    gr_raw = min(gr['stress_and_sf']['LATTICE-1']['SF_raw'], gr['stress_and_sf']['SKIN-1']['SF_raw'])
    un_raw = min(un['stress_and_sf']['LATTICE-1']['SF_raw'], un['stress_and_sf']['SKIN-1']['SF_raw'])
    ax.scatter([26.1], [gr['stress_and_sf']['LATTICE-1']['SF_p999']], s=160, marker='*', c='#059669', edgecolors='black', zorder=6, label='Graded Diamond 24->36%% ($SF_{p99.9}$=%.2f)' % gr['stress_and_sf']['LATTICE-1']['SF_p999'])
    ax.scatter([26.1], [gr_raw], s=95, marker='*', c='#10B981', edgecolors='black', zorder=6, label='Graded Whole-Part $SF_{raw}$=%.2f' % gr_raw)
    ax.scatter([26.1], [un_raw], s=75, marker='X', c='#6B7280', edgecolors='black', zorder=6, label='Iso-Mass Uniform $SF_{raw}$=%.2f' % un_raw)

    ax.axhline(1.50, color='#111827', ls='-', lw=1.1, label='Aerospace Target SF = 1.50')
    ax.axhline(1.320, color='#B91C1C', ls=':', lw=1.3, label='Tok & Fedai [1] Ti-6Al-4V (1.320)')
    ax.axhline(1.642, color='#4B5563', ls='-.', lw=1.1, label='Tok & Fedai [1] Maraging (1.642)')
    ax.set_xlabel('Target Relative Density (%)')
    ax.set_ylabel('Safety Factor (SF = $\\sigma_y / \\sigma_{vM}$)')
    ax.set_title('(a) Lattice $SF_{p99.9}$ (solid) & Whole-Part $SF_{raw}$ (dashed)')
    ax.set_xticks([20, 26.1, 35, 50])
    ax.set_xticklabels(['20%', '26.1%', '35%', '50%'])
    ax.set_ylim(0.45, 4.05)
    ax.legend(loc='upper left', ncol=2, fontsize=6.9, frameon=True)

    # Panel (b): Skin ceiling SF_raw & SF_p99.9
    ax2 = axes[1]
    for tname, (col, mk, lbl) in STYLE.items():
        xs, ys_raw, ys_p = [], [], []
        for r in rhos:
            rec = t1_sum.get('final_%s_r%02d' % (tname, r))
            if not rec or not rec.get('odb_meta', {}).get('completed'):
                continue
            xs.append(r)
            ys_raw.append(rec['stress_and_sf']['SKIN-1']['SF_raw'])
            ys_p.append(rec['stress_and_sf']['SKIN-1']['SF_p999'])
        ax2.plot(xs, ys_raw, color=col, marker=mk, lw=1.9, ms=5.5, label='%s (Skin $SF_{raw}$)' % lbl)
        ax2.plot(xs, ys_p, color=col, marker=mk, lw=1.0, ls=':', ms=4.0, alpha=0.75)
    ax2.scatter([26.1], [gr['stress_and_sf']['SKIN-1']['SF_raw']], s=150, marker='*', c='#059669', edgecolors='black', zorder=6, label='Graded Skin $SF_{raw}$=%.2f' % gr['stress_and_sf']['SKIN-1']['SF_raw'])
    ax2.axhline(1.50, color='#111827', ls='-', lw=1.1)
    ax2.axhline(1.642, color='#4B5563', ls='-.', lw=1.1)
    ax2.set_xlabel('Target Relative Density (%)')
    ax2.set_ylabel('Skin Safety Factor (SF)')
    ax2.set_title('(b) Outer Skin $SF_{raw}$ (solid) & $SF_{p99.9}$ (dotted)')
    ax2.set_xticks([20, 26.1, 35, 50])
    ax2.set_xticklabels(['20%', '26.1%', '35%', '50%'])
    ax2.set_ylim(1.15, 2.45)
    ax2.legend(loc='lower right', fontsize=7.5, frameon=True)

    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_sf_vs_density.png'), dpi=300)
    plt.close(fig)


def chart2_efficiency_and_stiffness(t1_sum):
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.8), dpi=300)
    rhos = [20, 35, 50]

    ax = axes[0]
    for tname, (col, mk, lbl) in STYLE.items():
        xs, eff_raw, eff_p = [], [], []
        for r in rhos:
            rec = t1_sum.get('final_%s_r%02d' % (tname, r))
            if not rec or not rec.get('odb_meta', {}).get('completed'):
                continue
            m = rec['volume_mass']['TOTAL_mass_kg']
            wp_raw = min(rec['stress_and_sf']['LATTICE-1']['SF_raw'], rec['stress_and_sf']['SKIN-1']['SF_raw'])
            lat_p = min(rec['stress_and_sf']['LATTICE-1']['SF_p999'], rec['stress_and_sf']['SKIN-1']['SF_p999'])
            xs.append(r)
            eff_raw.append(wp_raw / m)
            eff_p.append(lat_p / m)
        ax.plot(xs, eff_raw, color=col, marker=mk, lw=2.0, ms=6, label='%s (Whole $SF_{raw}$/kg)' % lbl)
        ax.plot(xs, eff_p, color=col, marker=mk, lw=1.1, ls='--', ms=4.5, alpha=0.7)

    gr = t1_sum['final_diamond_graded_24_36']
    un = t1_sum['final_diamond_unif_isomass']
    gr_wp = min(gr['stress_and_sf']['LATTICE-1']['SF_raw'], gr['stress_and_sf']['SKIN-1']['SF_raw']) / gr['volume_mass']['TOTAL_mass_kg']
    un_wp = min(un['stress_and_sf']['LATTICE-1']['SF_raw'], un['stress_and_sf']['SKIN-1']['SF_raw']) / un['volume_mass']['TOTAL_mass_kg']
    ax.scatter([26.1], [gr_wp], s=160, marker='*', c='#059669', edgecolors='black', zorder=6, label='Graded 24->36%% (%.2f /kg)' % gr_wp)
    ax.scatter([26.1], [un_wp], s=80, marker='X', c='#6B7280', edgecolors='black', zorder=6, label='Iso-Mass Unif (%.2f /kg)' % un_wp)
    ax.axhline(1.320 / 0.2014, color='#B91C1C', ls=':', lw=1.2, label='Tok & Fedai [1] Ti64 (6.55 /kg)')
    ax.set_xlabel('Target Relative Density (%)')
    ax.set_ylabel('Specific Safety Factor ($SF / m$, $\\mathrm{kg}^{-1}$)')
    ax.set_title('(a) Mass-Normalized Safety Factor ($SF_{raw}/m$ solid, $SF_{p99.9}/m$ dashed)')
    ax.set_xticks([20, 26.1, 35, 50])
    ax.set_xticklabels(['20%', '26.1%', '35%', '50%'])
    ax.set_ylim(1.8, 9.2)
    ax.legend(loc='upper left', ncol=2, fontsize=6.9, frameon=True)

    ax2 = axes[1]
    for tname, (col, mk, lbl) in STYLE.items():
        xs, ks, shares = [], [], []
        for r in rhos:
            rec = t1_sum.get('final_%s_r%02d' % (tname, r))
            if not rec or not rec.get('odb_meta', {}).get('completed'):
                continue
            xs.append(r)
            ks.append(rec['kinematics']['stiffness_k_N_per_mm'])
            shares.append(rec['strain_energy_ELSE_mJ']['LATTICE-1_share_pct'])
        ax2.plot(xs, ks, color=col, marker=mk, lw=2.0, ms=6, label=lbl)
    ax2.scatter([26.1], [gr['kinematics']['stiffness_k_N_per_mm']], s=160, marker='*', c='#059669', edgecolors='black', zorder=6, label='Graded 24->36%% (%.0f N/mm)' % gr['kinematics']['stiffness_k_N_per_mm'])
    ax2.scatter([26.1], [un['kinematics']['stiffness_k_N_per_mm']], s=80, marker='X', c='#6B7280', edgecolors='black', zorder=6, label='Iso-Mass Unif (%.0f N/mm)' % un['kinematics']['stiffness_k_N_per_mm'])
    ax2.set_xlabel('Target Relative Density (%)')
    ax2.set_ylabel('Bearing Stiffness $k$ (N/mm)')
    ax2.set_title('(b) Global Bearing-Bore Stiffness vs. Density')
    ax2.set_xticks([20, 26.1, 35, 50])
    ax2.set_xticklabels(['20%', '26.1%', '35%', '50%'])
    ax2.legend(loc='lower right', fontsize=7.8, frameon=True)

    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_sf_per_kg_and_stiffness.png'), dpi=300)
    plt.close(fig)


def chart3_rve_and_printability(pr):
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.8), dpi=300)
    fits = pr['rve_powerlaw_fits_all5']
    E_s, sy_s = 113763.0, 882.528
    rho_grid = np.linspace(0.18, 0.55, 80)

    # Panel (a): Gibson-Ashby Yield Strain eps_y(rho)
    ax = axes[0]
    for tname, (col, mk, lbl) in STYLE.items():
        f = fits[tname]
        E_curve = f['C_E'] * (rho_grid ** f['n_E']) * E_s
        sy_curve = f['C_s'] * (rho_grid ** f['n_s']) * sy_s
        eps_pct = 100.0 * sy_curve / E_curve
        ax.plot(rho_grid * 100.0, eps_pct, color=col, lw=2.0, label='%s ($n_E=%.2f, n_s=%.2f$)' % (lbl, f['n_E'], f['n_s']))
    ax.axvline(20, color='#6B7280', ls=':', lw=1.0)
    ax.axvline(50, color='#6B7280', ls=':', lw=1.0)
    ax.set_xlabel('Relative Density $\\rho$ (%)')
    ax.set_ylabel('RVE First-Yield Strain $\\varepsilon_y = \\sigma_y^* / E^*$ (%)')
    ax.set_title('(a) Power-Law Yield Strain Decay ($n_E > n_s$)')
    ax.legend(loc='upper right', fontsize=7.6, frameon=True)

    # Panel (b): 3D EDT Medial-Ridge Wall Thickness & Powder Throat
    ax2 = axes[1]
    cases = pr['cases']
    for tname, (col, mk, lbl) in STYLE.items():
        xs, wmed, thr = [], [], []
        for r in (20, 35, 50):
            c = cases['%s_r%02d' % (tname, r)]
            xs.append(r)
            wmed.append(c['wall_median_mm'])
            thr.append(c['throat_p05_mm'])
        ax2.plot(xs, wmed, color=col, marker=mk, lw=2.0, ms=6, label='%s (Wall median)' % lbl)
        ax2.plot(xs, thr, color=col, marker=mk, lw=1.1, ls='--', ms=4.5, alpha=0.65)
    gcase = cases['diamond_graded_24_36']
    ax2.scatter([24, 36], [gcase['base_024']['wall_median_mm'], gcase['hot_036']['wall_median_mm']], s=130, marker='*', c='#059669', edgecolors='black', zorder=6, label='Graded Diamond (Base 0.24 / Hot 0.36)')
    ax2.axhline(0.635, color='#DC2626', ls='-', lw=1.3, label='LPBF Min Feature = 0.635 mm [1]')
    ax2.axhline(1.500, color='#0369A1', ls='-.', lw=1.2, label='Min Powder Throat Guide = 1.50 mm')
    ax2.set_xlabel('Target Relative Density (%)')
    ax2.set_ylabel('3D EDT Wall / Throat Size (mm)')
    ax2.set_title('(b) 3D EDT Wall Thickness (solid) & p05 Void Throat (dashed)')
    ax2.set_xticks([20, 24, 35, 50])
    ax2.set_xticklabels(['20%', '24%', '35%', '50%'])
    ax2.set_ylim(0.55, 2.60)
    ax2.legend(loc='upper left', ncol=2, fontsize=6.8, frameon=True)

    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_rve_scaling_and_printability.png'), dpi=300)
    plt.close(fig)


def chart4_mesh_and_shearlocking(tw, sub, t1_sum):
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.7), dpi=300)

    # Panel (a): Thin-wall cantilever tip deflection error vs Timoshenko for t = 0.641 mm
    ax = axes[0]
    for etype, col, mk in [('C3D8', '#DC2626', 'o'), ('C3D8I', '#0F766E', 's'), ('C3D20R', '#2563EB', '^')]:
        for t_val, ls in [(0.534, ':'), (0.641, '-'), (0.961, '--')]:
            pts = sorted([r for r in tw if r['etype'] == etype and abs(r['t_mm'] - t_val) < 0.005], key=lambda x: x['nz'])
            xs = [p['nz'] for p in pts]
            ys = [abs(p['w_err_vs_timo_pct']) for p in pts]
            lbl = '%s (t=%.3f mm)' % (etype, t_val) if t_val == 0.641 else None
            ax.plot(xs, ys, color=col, marker=mk, ls=ls, lw=1.8 if t_val == 0.641 else 1.0, alpha=0.95 if t_val == 0.641 else 0.45, label=lbl)
    ax.set_xlabel('Elements Through Wall Thickness ($N_z$)')
    ax.set_ylabel('|Tip Deflection Error vs. Timoshenko| (%)')
    ax.set_title('(a) Thin-Wall Shear Locking (solid: $t=0.641$ mm; dashed: $0.534/0.961$)')
    ax.set_xticks([1, 2, 3])
    ax.set_yscale('log')
    ax.legend(loc='upper right', fontsize=8.0, frameon=True)

    # Panel (b): Submodel h=0.20 mm (C3D8 box7/box10 & C3D8I box7) vs Global h=0.45 mm
    ax2 = axes[1]
    gr = t1_sum['final_diamond_graded_24_36']['stress_and_sf']['LATTICE-1']
    labels = ['Global\nh=0.45 C3D8', 'Submodel\nh=0.20 Box7\nC3D8', 'Submodel\nh=0.20 Box10\nC3D8', 'Submodel\nh=0.20 Box7\nC3D8I']
    sub_map = {r['job']: r for r in sub}
    p999_vals = [gr['p999_elmax_MPa'], sub_map['sub_h020_box7_c3d8']['lat_int_p999_MPa'], sub_map['sub_h020_box10_c3d8']['lat_int_p999_MPa'], sub_map['sub_h020_box7_c3d8i']['lat_int_p999_MPa']]
    max_vals = [gr['max_ip_mises_MPa'], sub_map['sub_h020_box7_c3d8']['lat_int_max_MPa'], sub_map['sub_h020_box10_c3d8']['lat_int_max_MPa'], sub_map['sub_h020_box7_c3d8i']['lat_int_max_MPa']]
    x_pos = np.arange(len(labels))
    w = 0.34
    b1 = ax2.bar(x_pos - w / 2, p999_vals, width=w, color='#0F766E', label='Lattice $p99.9$ von Mises')
    b2 = ax2.bar(x_pos + w / 2, max_vals, width=w, color='#D97706', label='Interior Raw Peak von Mises')
    ax2.axhline(588.35, color='#DC2626', ls='--', lw=1.2, label='Allowable 588.4 MPa (SF=1.5)')
    for bars in (b1, b2):
        for bar in bars:
            h_v = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2.0, h_v + 8, '%.0f' % h_v, ha='center', va='bottom', fontsize=7.5)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(labels)
    ax2.set_ylabel('Von Mises Stress (MPa)')
    ax2.set_title('(b) Hotspot Convergence & $C3D8$ vs. $C3D8I$ Submodel')
    ax2.set_ylim(0, max(max_vals) * 1.18)
    ax2.legend(loc='upper left', fontsize=7.6, frameon=True)

    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_mesh_and_shearlocking.png'), dpi=300)
    plt.close(fig)


def chart5_ring_fix(t1_man):
    fig, ax = plt.subplots(figsize=(11.2, 4.6), dpi=300)
    keep_order = [
        ('final_diamond_r35', 'Diamond\n35%'),
        ('final_gyroid_r20', 'Gyroid\n20%'),
        ('final_gyroid_r35', 'Gyroid\n35%'),
        ('final_schwarzp_r35', 'Schwarz-P\n35%'),
        ('final_iwp_r35', 'I-WP\n35%'),
        ('final_splitp_r20', 'Split-P\n20%'),
        ('final_splitp_r35', 'Split-P\n35%'),
        ('final_diamond_graded_24_36', 'Diamond\nGraded'),
    ]
    jmap = {j['job']: j for j in t1_man['jobs']}
    jobs = [jmap[k] for k, _ in keep_order if k in jmap]
    labels = [lbl for k, lbl in keep_order if k in jmap]
    before = [j['ring_legacy_pct'] for j in jobs]
    after = [j['ring_anchored_pct'] for j in jobs]
    x = np.arange(len(jobs))
    w = 0.36
    b1 = ax.bar(x - w / 2, before, width=w, color='#DC2626', alpha=0.85, label='Legacy Filter (Largest Component Only)')
    b2 = ax.bar(x + w / 2, after, width=w, color='#0F766E', label='Method 1 (Skin-Anchored Filter)')
    for bars in (b1, b2):
        for bar in bars:
            hv = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2.0, hv + 1.4, '%.1f%%' % hv, ha='center', va='bottom', fontsize=7.6)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel('Bearing-Ring Cavity Retention (%)')
    ax.set_title('Elimination of Hollow Bearing Ring Artifacts via Skin-Anchored Connectivity (h = 0.45 mm, L = 10 mm)')
    ax.set_ylim(0, 122)
    ax.legend(loc='upper right', ncol=2, frameon=True)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_ring_fix_compare.png'), dpi=300)
    plt.close(fig)


def main():
    t1_sum, t1_man, pr, tw, sub, h035 = load_all()
    chart1_sf_vs_density(t1_sum)
    chart2_efficiency_and_stiffness(t1_sum)
    chart3_rve_and_printability(pr)
    chart4_mesh_and_shearlocking(tw, sub, t1_sum)
    chart5_ring_fix(t1_man)
    print('Rendered all 5 publication matplotlib charts to', FIG_DIR)


if __name__ == '__main__':
    main()
