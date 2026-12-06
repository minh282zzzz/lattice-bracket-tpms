# -*- coding: utf-8 -*-
r"""C9 vs C10 core stress figure (2x2: iso, Y slice through each design's peak). Image composition only.
Inputs: D:\Claude\figs_lattice_cut\raw\graded_*.png (C9) and figs_raw\c10_*.png (render_c10_slices.py); same 0-588 MPa scale.
Run: python compose_c10_fig.py"""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
C9 = r'D:\Claude\figs_lattice_cut\raw'
C10 = os.path.join(HERE, '..', 'figs_raw')
OUT = os.path.join(HERE, '..', '..', 'cycle_final_20261202', '01_Reports', 'figures')
LAB = {'en': [u'(a) C9, L 10, 24\u219236 %: iso', u'(b) C10, L 12, 27\u219236 %: iso',
              u'(c) C9: slice y = \u22120.23 mm (peak)', u'(d) C10: slice y = 1.58 mm (peak)'],
       'vi': [u'(a) C9, L 10, 24\u219236 %: g\u00f3c nh\u00ecn iso', u'(b) C10, L 12, 27\u219236 %: g\u00f3c nh\u00ecn iso',
              u'(c) C9: m\u1eb7t c\u1eaft y = \u22120.23 mm (\u0111\u1ec9nh)', u'(d) C10: m\u1eb7t c\u1eaft y = 1.58 mm (\u0111\u1ec9nh)']}
files = [os.path.join(C9, 'graded_iso.png'), os.path.join(C10, 'c10_iso.png'),
         os.path.join(C9, 'graded_slice_Y.png'), os.path.join(C10, 'c10_slice_Y.png')]
ims = [Image.open(f).convert('RGB') for f in files]
w, h = ims[0].size
assert all(i.size == (w, h) for i in ims), [i.size for i in ims]
font = ImageFont.truetype('arial.ttf', 46)
for lang, labels in LAB.items():
    sheet = Image.new('RGB', (2 * w, 2 * (h + 70)), 'white')
    d = ImageDraw.Draw(sheet)
    for k, im in enumerate(ims):
        x, y = (k % 2) * w, (k // 2) * (h + 70)
        sheet.paste(im, (x, y + 70))
        d.text((x + 40, y + 10), labels[k], fill='black', font=font)
    p = os.path.join(OUT, 'fig_c10_core_%s.png' % lang)
    sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save(p)
    print('wrote', p)
