# -*- coding: utf-8 -*-
"""Step A figure: (a) raw lattice peak vs voxel size, voxel vs smooth geometry; (b, c) element-max von Mises on the
y-slice through the junction peak, voxel h 0.15 against smooth R_fil 1.0 h 0.15. Values from RESULTS.md / ODB dumps.
Run: python plot_stepA_fig.py"""
import os, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', 'stepA')
OUT = os.path.join(HERE, '..', '..', 'cycle_final_20261202', '01_Reports', 'figures')
LIM = 588.35
SER = [('voxel, sharp corner, box ±7', [0.30, 0.20, 0.15], [501.51, 633.24, 718.23], 'o-'),
       ('smooth, fillet 0.5, box ±7', [0.30, 0.20, 0.15], [485.04, 499.64, 545.46], 's-'),
       ('smooth, fillet 0.5, box ±4', [0.15, 0.10], [557.44, 605.42], 's--'),
       ('smooth, fillet 1.0, box ±4', [0.15, 0.10], [493.84, 527.61], '^-'),
       ('smooth, fillet 1.0, box ±3', [0.10, 0.07], [465.21, 501.37], '^--'),
       ('smooth, fillet 1.0, box ±2.2', [0.10, 0.07, 0.05], [483.87, 514.29, 525.94], 'D-')]
VI = {'voxel, sharp corner, box ±7': 'voxel, góc nhọn, hộp ±7', 'smooth, fillet 0.5, box ±7': 'trơn, fillet 0,5, hộp ±7',
      'smooth, fillet 0.5, box ±4': 'trơn, fillet 0,5, hộp ±4', 'smooth, fillet 1.0, box ±4': 'trơn, fillet 1,0, hộp ±4',
      'smooth, fillet 1.0, box ±3': 'trơn, fillet 1,0, hộp ±3',
      'smooth, fillet 1.0, box ±2.2': 'trơn, fillet 1,0, hộp ±2,2'}
TXT = {'en': ('voxel size h (mm)', 'lattice raw peak (MPa)', 'limit 588 MPa (SF 1.5)', '(a) Raw peak vs mesh size',
              '(b) Voxel, h 0.15\ny = %.2f mm', '(c) Smooth, fillet 1.0, h 0.15\ny = %.2f mm', 'von Mises (MPa), grey > 588', 'x (mm)', 'z (mm)'),
       'vi': ('kích thước voxel h (mm)', 'đỉnh raw lattice (MPa)', 'giới hạn 588 MPa (SF 1,5)', '(a) Đỉnh raw theo cỡ lưới',
              '(b) Voxel, h 0,15\ny = %.2f mm', '(c) Trơn, fillet 1,0, h 0,15\ny = %.2f mm', 'von Mises (MPa), xám > 588', 'x (mm)', 'z (mm)')}
def slice_ax(ax, f, y0, title):
    d = np.load(os.path.join(A, f)); c, s, h = d['cen'], d['s'], float(d['h'])
    m = np.abs(c[:, 1] - y0) <= 0.5 * h
    cmap = plt.get_cmap('viridis').copy(); cmap.set_over('0.6')
    sc = ax.scatter(c[m, 0], c[m, 2], c=s[m], s=6, marker='s', cmap=cmap, norm=Normalize(0, LIM), linewidths=0)
    ax.set_xlim(101.5, 107.5); ax.set_ylim(61, 67); ax.set_aspect('equal'); ax.set_title(title, fontsize=9)
    return sc
for lang, t in TXT.items():
    fig = plt.figure(figsize=(11, 3.6)); gs = fig.add_gridspec(1, 3, width_ratios=[1.15, 1, 1])
    ax = fig.add_subplot(gs[0])
    for lab, h, v, st in SER:
        ax.plot(h, v, st, lw=1.5, ms=5, label=lab if lang == 'en' else VI[lab])
    ax.axhline(LIM, color='k', lw=1, ls=':'); ax.text(0.05, LIM + 5, t[2], fontsize=7, ha='right')
    ax.invert_xaxis(); ax.set_xlabel(t[0]); ax.set_ylabel(t[1]); ax.set_title(t[3], fontsize=9); ax.legend(fontsize=6.5, loc='upper left', bbox_to_anchor=(0, 0.93))
    ax.grid(alpha=0.3)
    a2 = fig.add_subplot(gs[1]); slice_ax(a2, 'c10_grad_h015_box7_field.npz', 1.725, t[4] % 1.725); a2.set_xlabel(t[7]); a2.set_ylabel(t[8])
    a3 = fig.add_subplot(gs[2]); sc = slice_ax(a3, 'c10s_h015_box4_r10_field.npz', 1.57, t[5] % 1.57); a3.set_xlabel(t[7])
    cb = fig.colorbar(sc, ax=[a2, a3], extend='max', shrink=0.9); cb.set_label(t[6], fontsize=8)
    p = os.path.join(OUT, 'fig_c10_smooth_%s.png' % lang); fig.savefig(p, dpi=200, bbox_inches='tight'); print('wrote', p)
