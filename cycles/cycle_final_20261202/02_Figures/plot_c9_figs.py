# -*- coding: utf-8 -*-
"""Cycle 9 report figures, English and Vietnamese. Plotting and image composition only; nothing is solved.
Inputs: cycle9_corrected\\RESULTS.md and the Abaqus/Viewer renders written by figs_lattice_cut\\render_*.py.
Also redraws charts 3 and 4 of plot_final_charts.py as *_v2.png (the stored PNGs predate the current code).
Run: python plot_c9_figs.py
"""
import os
import re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, '..', '..', 'cycle9_corrected', 'RESULTS.md')
RAW = r'D:\Claude\figs_lattice_cut\raw'
H = ['0.30', '0.20', '0.15']

TXT = {
    'en': {'graded': u'Graded 24\u219236 %', 'unif': u'Uniform, equal mass (26.0 %)',
           'series': [u'Graded 24\u219236 %', u'Uniform, equal mass (same box)', u'Uniform (box on its own peak)'],
           'qty': [u'Interior raw peak', u'Interior p99.9', u'Volume average, R = 0.5 mm'],
           'x': u'Voxel size h (mm), finer to the right', 'y': u'von Mises stress (MPa)', 'lim': u'Limit 588 (SF 1.5)',
           'modes': [u'Mode 1: \u03bb = \u221215.42 (global)', u'Mode 2: \u03bb = \u221222.69 (global)',
                     u'Mode 3: \u03bb = \u221229.36 (local, skin)', u'Mode 3, enlarged: neck above the bearing ring']},
    'vi': {'graded': u'Ph\u00e2n b\u1eadc 24\u219236 %', 'unif': u'\u0110\u1ec1u c\u00f9ng kh\u1ed1i l\u01b0\u1ee3ng (26.0 %)',
           'series': [u'Ph\u00e2n b\u1eadc 24\u219236 %', u'\u0110\u1ec1u c\u00f9ng kh\u1ed1i l\u01b0\u1ee3ng (c\u00f9ng h\u1ed9p)', u'\u0110\u1ec1u (h\u1ed9p quanh \u0111\u1ec9nh ri\u00eang)'],
           'qty': [u'\u0110\u1ec9nh th\u00f4 v\u00f9ng trong', u'p99.9 v\u00f9ng trong', u'Trung b\u00ecnh th\u1ec3 t\u00edch, R = 0.5 mm'],
           'x': u'C\u1ee1 voxel h (mm), m\u1ecbn d\u1ea7n sang ph\u1ea3i', 'y': u'\u1ee8ng su\u1ea5t von Mises (MPa)', 'lim': u'Gi\u1edbi h\u1ea1n 588 (SF 1.5)',
           'modes': [u'Mode 1: \u03bb = \u221215.42 (to\u00e0n c\u1ee5c)', u'Mode 2: \u03bb = \u221222.69 (to\u00e0n c\u1ee5c)',
                     u'Mode 3: \u03bb = \u221229.36 (c\u1ee5c b\u1ed9 \u1edf v\u1ecf)', u'Mode 3 ph\u00f3ng to: v\u00f9ng c\u1ed5 ph\u00eda tr\u00ean \u1ed5 \u0111\u1ee1']},
}


def read_results():
    data = {}
    for line in open(RESULTS, encoding='utf-8', errors='replace'):
        c = [x.strip() for x in line.split('|')[1:-1]]
        m = re.match(r'c9_(grad|unif)_h0(\d\d)_(box7|pk7)$', c[0] if c else '')
        if m:
            data[m.group(1), m.group(3), '0.' + m.group(2)] = (
                float(c[7].split('@')[0]), float(c[9]), float(re.findall(r'([\d.]+) \(\d+\)', c[11])[2]))
    assert len(data) == 9, sorted(data)
    assert data['grad', 'box7', '0.20'][0] == 665.38 and data['unif', 'box7', '0.15'][0] == 972.83
    return data


def mesh_chart(data, lang):
    t = TXT[lang]
    series = [('grad', 'box7', '#2a78d6', '-', 'o'), ('unif', 'box7', '#eb6834', '-', 's'), ('unif', 'pk7', '#eb6834', '--', 'D')]
    fig, axes = plt.subplots(1, 3, figsize=(10.0, 4.3), sharey=True, dpi=220)
    for k, ax in enumerate(axes):
        for (kind, box, color, ls, mk), name in zip(series, t['series']):
            y = [data[kind, box, h][k] for h in H]
            ax.plot(range(3), y, ls=ls, marker=mk, color=color, lw=1.8, ms=6.5, mec='white', mew=0.8, label=name)
            if box == 'box7':
                for i, v in enumerate(y):
                    ax.annotate('%.0f' % v, (i, v), xytext=(0, 8 if kind == 'unif' else -15),
                                textcoords='offset points', ha='center', fontsize=8.5)
        ax.set_title(t['qty'][k], fontsize=10, loc='left')
        ax.set_xticks(range(3), H)
        ax.set_xlim(-0.3, 2.3)
        ax.grid(axis='y', color='#e4e3df', lw=0.8)
        ax.spines[['top', 'right']].set_visible(False)
    axes[1].set_xlabel(t['x'])
    axes[0].axhline(588.35, color='#52514e', lw=1, ls=':')
    axes[0].text(2.3, 545, t['lim'], ha='right', fontsize=8.5, color='#52514e')
    axes[0].set_ylim(150, 1050)
    axes[0].set_ylabel(t['y'])
    fig.legend(*axes[0].get_legend_handles_labels(), loc='upper center', ncol=3, frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(os.path.join(HERE, 'fig_c9_mesh_sens_%s.png' % lang))
    plt.close(fig)


def load(name):
    return Image.open(os.path.join(RAW, name + '.png')).convert('RGB')


def model(name):
    """Crop the model out of a render: skip the legend column, then trim the near-white background."""
    im = load(name).crop((470, 0, 2200, 1333))
    box = ImageChops.difference(im, Image.new('RGB', im.size, 'white')).convert('L').point(lambda v: 255 if v > 12 else 0).getbbox()
    return im.crop((max(box[0] - 15, 0), max(box[1] - 15, 0), min(box[2] + 15, im.width), min(box[3] + 15, im.height)))


def grid(out, rows, legend=None, cell=(960, 640)):
    left = 290 if legend else 10
    w = left + max(len(r) for r in rows) * (cell[0] + 20)
    img = Image.new('RGB', (w, 10 + len(rows) * (cell[1] + 56)), 'white')
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', 34)
    if legend:
        img.paste(load(legend).crop((30, 60, 300, 475)), (5, 60))
    for j, r in enumerate(rows):
        y = 10 + j * (cell[1] + 56)
        for i, (head, pic) in enumerate(r):
            x = left + i * (cell[0] + 20)
            d.text((x + 10, y), head, font=font, fill='black')
            f = min(cell[0] / float(pic.width), cell[1] / float(pic.height))
            p = pic.resize((int(pic.width * f), int(pic.height * f)), Image.NEAREST if f > 1 else Image.LANCZOS)
            img.paste(p, (x + (cell[0] - p.width) // 2, y + 50 + (cell[1] - p.height) // 2))
    img.save(os.path.join(HERE, out))


def redraw_old_charts():
    import plot_final_charts as p
    t1, _, pr, tw, sub, _ = p.load_all()
    real = p.plt.Figure.savefig

    def renamed(fig, path, **kw):
        real(fig, path.replace('.png', '_v2.png'), **kw)
    p.plt.Figure.savefig = renamed
    try:
        p.chart3_rve_and_printability(pr)
        p.chart4_mesh_and_shearlocking(tw, sub, t1)
    finally:
        p.plt.Figure.savefig = real


if __name__ == '__main__':
    old = [os.path.join(HERE, n) for n in ('fig_mesh_and_shearlocking.png', 'fig_rve_scaling_and_printability.png')]
    stamps = [os.path.getmtime(f) for f in old]
    redraw_old_charts()
    assert [os.path.getmtime(f) for f in old] == stamps, 'old figures must not be overwritten'
    plt.rcdefaults()
    data = read_results()
    for lang in ('en', 'vi'):
        t = TXT[lang]
        mesh_chart(data, lang)
        grid('fig_c9_core_iso_%s.png' % lang, [[(t['graded'], model('graded_iso')), (t['unif'], model('unif_iso'))]], 'unif_iso')
        grid('fig_c9_core_slice_z_%s.png' % lang,
             [[(t['graded'], model('graded_slice_Z')), (t['unif'], model('unif_slice_Z'))]], 'unif_slice_Z')
        pics = [model('mode1_iso'), model('mode2_iso'), model('mode3_iso'), load('mode3_iso').crop((1370, 790, 1560, 925))]
        cells = list(zip(t['modes'], pics))
        grid('fig_c9_buckle_%s.png' % lang, [cells[:2], cells[2:]], cell=(900, 640))
    print('OK')
