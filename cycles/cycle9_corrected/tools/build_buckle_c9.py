# -*- coding: utf-8 -*-
"""Linear eigenvalue buckling decks. NO SOLVE.
  python build_buckle_c9.py                 -> ..\\p7_buckle\\c9_buckle_graded.inp (final graded design, same load/BC/tie)
  python build_buckle_c9.py bench <folder>  -> small Euler column used to check the step and the .dat parser
lambda multiplies the load in the step (the full 4000/-4000 N bearing load).
"""
from __future__ import print_function, division
import io
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = (r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_final_20261202'
       r'\04_Simulations_Tier1\final_diamond_graded_24_36.inp')
N_MODES = 5


def buckle_step(load_lines):
    # minimum eigenvalue 0: only modes for the load as applied, not for the reversed load
    # follower=NO: the bearing load keeps its direction; with the default follower traction the check column
    # gave 588.9 instead of 149.7
    assert load_lines.startswith('*Dsload\n')
    load_lines = load_lines.replace('*Dsload\n', '*Dsload, follower=NO\n', 1)
    return ('*Step, name=Buckle, perturbation\n*Buckle, eigensolver=lanczos\n%d, 0.\n%s'
            '*Output, field\n*Node Output\nU\n*End Step\n' % (N_MODES, load_lines))


def build_bracket():
    out = os.path.join(HERE, '..', 'p7_buckle')
    if not os.path.exists(out):
        os.makedirs(out)
    dst = os.path.join(out, 'c9_buckle_graded.inp')
    assert not os.path.exists(dst), 'deck exists, not overwritten: ' + dst
    text = io.open(SRC, 'r', newline='').read().replace('\r\n', '\n')
    head, step = text.split('\n*Step, name=Load', 1)
    load = re.search(r'\*Dsload\n(?:[^*\n][^\n]*\n)+', step).group(0)
    assert load.count('TRVEC') == 1 and '*Boundary' in head, 'unexpected source step'
    io.open(dst, 'w', newline='').write(head + u'\n' + buckle_step(load))
    print('wrote', os.path.abspath(dst))


def build_bench(folder):
    """Cantilever column 2 x 2 x 50 mm, 1 N total in compression: Euler lambda = pi^2 E I / (4 L^2)."""
    a, L, n, m, E = 2.0, 50.0, 4, 100, 113763.0
    nid = lambda i, j, k: 1 + i + (n + 1) * (j + (n + 1) * k)
    w = ['*Node']
    w += ['%d, %g, %g, %g' % (nid(i, j, k), i * a / n, j * a / n, k * L / m)
          for k in range(m + 1) for j in range(n + 1) for i in range(n + 1)]
    w.append('*Element, type=C3D8I, elset=ALL')
    e = 0
    for k in range(m):
        for j in range(n):
            for i in range(n):
                e += 1
                c = [nid(i + di, j + dj, k + dk) for dk in (0, 1) for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))]
                w.append(', '.join(str(v) for v in [e] + c))
    w += ['*Nset, nset=BASE, generate', '1, %d, 1' % (n + 1) ** 2,
          '*Surface, type=ELEMENT, name=TOP', '%s, S2' % 'TOPEL',
          '*Elset, elset=TOPEL, generate', '%d, %d, 1' % (e - n * n + 1, e),
          '*Material, name=TI64', '*Elastic', '%g, 0.35' % E, '*Solid Section, elset=ALL, material=TI64', ',',
          '*Boundary', 'BASE, ENCASTRE']
    load = '*Dsload\nTOP, TRVEC, %.10g, 0., 0., -1.\n' % (1.0 / a ** 2)
    path = os.path.join(folder, 'bench_euler.inp')
    open(path, 'w').write('\n'.join(w) + '\n' + buckle_step(load))
    print('wrote', path, 'Euler lambda = %.2f' % (math.pi ** 2 * E * (a ** 4 / 12) / (4 * L ** 2)))


if __name__ == '__main__':
    if sys.argv[1:2] == ['bench']:
        build_bench(sys.argv[2])
    else:
        build_bracket()
