# -*- coding: utf-8 -*-
"""C9 post-processing (read-only on ODBs). Appends one row per run to ..\\RESULTS.md.
  abaqus python post_c9.py sub <job_prefix> [--meta meta.npz] [--name rowname]
  abaqus python post_c9.py global <verify.json> <job.inp> <job.dat> [--name rowname]
  abaqus python post_c9.py buckle <job.dat> [--name rowname]
  abaqus python post_c9.py selftest
"""
from __future__ import print_function, division
import json
import os
import re
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, '..', 'RESULTS.md')
R = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_final_20261202'
SY = 882.528
LIMIT = SY / 1.5
CUT_MARGIN = 1.5            # mm inside every cut face
RADII = (0.15, 0.30, 0.50)  # mm, volume-average spheres at the interior peak
HEAD = ('| job | h | element | DOF | untied | mass kg | k N/mm | lattice raw max MPa @ xyz | SF raw | p99.9 | p99 | '
        'vol.avg R0.15 / 0.30 / 0.50 (n) | guards / note |\n' + '|---' * 13 + '|\n')


def untied_nodes(dat_path):
    txt = ' '.join(open(dat_path, 'r').read().split())
    return sorted(set(int(n) for n in re.findall(r'NODE (\d+) INSTANCE LATTICE-1 WILL NOT BE TIED', txt)))


def node_xyz(inp_path, labels):
    """Coordinates of lattice nodes, read from the deck."""
    want, out, in_lat, in_node = set(labels), {}, False, False
    for line in open(inp_path, 'r'):
        if line.startswith('*'):
            u = line.upper()
            if u.startswith('*PART') or u.startswith('*INSTANCE'):
                in_lat = 'LATTICE' in u
            in_node = u.startswith('*NODE') and not u.startswith('*NODE ')
        elif in_node and in_lat:
            p = line.split(',')
            if int(p[0]) in want:
                out[int(p[0])] = [float(v) for v in p[1:4]]
    return out


def sub_stats(cent, is_lat, box, el_max, el_mean):
    inside = np.ones(len(cent), dtype=bool)
    for d in range(3):
        inside &= (cent[:, d] - box[2 * d] >= CUT_MARGIN - 1e-9) & (box[2 * d + 1] - cent[:, d] >= CUT_MARGIN - 1e-9)
    sel = np.nonzero(inside & is_lat)[0]
    assert len(sel), 'no interior lattice element'
    peak = sel[np.argmax(el_max[sel])]
    avg = []
    for r in RADII:
        near = is_lat & (((cent - cent[peak]) ** 2).sum(1) <= r * r + 1e-9)
        avg.append((r, float(el_mean[near].mean()), int(near.sum())))
    return {'interior_lat_elems': int(len(sel)), 'raw_max_MPa': float(el_max[peak]),
            'peak_xyz': [round(float(v), 3) for v in cent[peak]], 'SF_raw': SY / float(el_max[peak]),
            'p999_MPa': float(np.percentile(el_max[sel], 99.9)), 'p99_MPa': float(np.percentile(el_max[sel], 99.0)),
            'elems_over_limit': int((el_max[sel] > LIMIT).sum()), 'vol_avg': avg}


def read_sub(prefix, meta_path):
    from odbAccess import openOdb
    from abaqusConstants import INTEGRATION_POINT
    m = np.load(meta_path)
    h, box, n = float(m['h']), m['box'], len(m['ki'])
    cent = np.column_stack([box[0] + (m['ki'] + 0.5) * h, box[2] + (m['kj'] + 0.5) * h, box[4] + (m['kk'] + 0.5) * h])
    odb = openOdb(str(prefix + '.odb'), readOnly=True)
    inst = odb.rootAssembly.instances['PART-1-1']
    assert len(inst.elements) == n, 'meta does not belong to this ODB (%d / %d elements)' % (n, len(inst.elements))
    if os.path.exists(prefix + '_xyz.npy'):   # body-fitted deck: nodes were moved, use true centroids
        xyz = dict((nd.label, nd.coordinates) for nd in inst.nodes)
        cent = np.array([np.mean([xyz[c] for c in el.connectivity], 0) for el in inst.elements])
    el_max, el_sum, el_n = np.zeros(n), np.zeros(n), np.zeros(n)
    s = odb.steps['SUB'].frames[-1].fieldOutputs['S'].getSubset(position=INTEGRATION_POINT)
    for blk in s.bulkDataBlocks:
        i = np.asarray(blk.elementLabels, dtype=np.int64) - 1
        v = np.asarray(blk.mises, dtype=np.float64).ravel()
        np.maximum.at(el_max, i, v)
        np.add.at(el_sum, i, v)
        np.add.at(el_n, i, 1.0)
    dof = 3 * len(inst.nodes)
    etype = str(inst.elements[0].type)
    odb.close()
    assert (el_n > 0).all(), 'elements without stress output'
    out = sub_stats(cent, np.asarray(m['is_lat'], dtype=bool), box, el_max, el_sum / el_n)
    out.update(h=h, element=etype, dof=dof, odb=prefix + '.odb')
    return out


def append_row(cols):
    new = not os.path.exists(RESULTS)
    with open(RESULTS, 'a') as fp:
        if new:
            fp.write('# C10 results\n\nSubmodels: lattice elements >= %.1f mm inside every cut face, element value = max over IPs. '
                     'Acceptance: raw max <= %.0f MPa, junction peaks judged by the convergence study (G1).\n\n' % (CUT_MARGIN, LIMIT))
            fp.write(HEAD)
        fp.write('| ' + ' | '.join(str(c) for c in cols) + ' |\n')


def do_sub(prefix, meta, name):
    o = read_sub(prefix, meta or prefix + '_meta.npz')
    json.dump(o, open((meta or prefix + '_meta.npz')[:-len('_meta.npz')] + '_sub.json', 'w'), indent=2)
    avg = ' / '.join('%.1f (%d)' % (v, c) for _, v, c in o['vol_avg'])
    append_row([name or os.path.basename(prefix), '%.2f' % o['h'], o['element'], o['dof'], '-', '-', '-',
                '%.2f @ %s' % (o['raw_max_MPa'], o['peak_xyz']), '%.3f' % o['SF_raw'], '%.2f' % o['p999_MPa'],
                '%.2f' % o['p99_MPa'], avg, '%d elems over limit' % o['elems_over_limit']])
    print('DONE', name or os.path.basename(prefix), 'raw %.2f p99.9 %.2f' % (o['raw_max_MPa'], o['p999_MPa']))


def do_global(vjson, inp, dat, name):
    v = json.load(open(vjson))
    assert v['odb_meta']['completed'], 'job not completed'
    lat = v['stress_and_sf']['LATTICE-1']
    skin = v['stress_and_sf']['SKIN-1']
    ids = untied_nodes(dat)
    xyz = node_xyz(inp, ids)
    name = name or os.path.basename(inp)[:-4]
    json.dump({'untied': [[i, xyz.get(i)] for i in ids]},
              open(os.path.join(os.path.dirname(os.path.abspath(vjson)), name + '_untied.json'), 'w'), indent=1)
    note = 'skin max %.1f; F err %.1e' % (skin['max_ip_mises_MPa'], v['statics']['F_rel_error'])
    man = os.path.dirname(os.path.abspath(inp))
    for f in os.listdir(man):
        if f.startswith('manifest_') and f.endswith('.json'):
            for j in json.load(open(os.path.join(man, f)))['jobs']:
                if j['job'] == name:
                    g = j['guards']
                    note += '; wall %.2f mm, removed %.2f %%' % (g['wall_mm'], 100 * g['removed_frac'])
    peak = lat['peak']
    append_row([name, '0.45', 'C3D8+C3D10', '-', len(ids), '%.6f' % v['volume_mass']['TOTAL_mass_kg'],
                '%.1f' % v['kinematics']['stiffness_k_N_per_mm'],
                '%.2f @ %s' % (lat['max_ip_mises_MPa'], peak['approx_xyz']), '%.3f' % lat['SF_raw'],
                '%.2f' % lat['p999_elmax_MPa'], '%.2f' % lat['p99_elmax_MPa'], '-', note])
    print('DONE', name, 'untied', len(ids), 'k %.1f' % v['kinematics']['stiffness_k_N_per_mm'])


def eigenvalues(dat_path):
    txt = open(dat_path, 'r').read()
    tab = txt.split('MODE NO      EIGENVALUE', 1)
    assert len(tab) == 2, 'no eigenvalue table in ' + dat_path
    out = []
    for line in tab[1].splitlines():
        m = re.match(r'\s+(\d+)\s+([-+0-9.Ee]+)\s*$', line)
        if m:
            out.append(float(m.group(2)))
        elif out and line.strip():
            break
    assert out, 'eigenvalue table is empty'
    return out


def do_buckle(dat, name):
    ev = eigenvalues(dat)
    name = name or os.path.basename(dat)[:-4]
    append_row([name, '0.45', 'buckle', '-', len(untied_nodes(dat)), '-', '-', '-', '-', '-', '-', '-',
                'lambda ' + ', '.join('%.4g' % v for v in ev) + ' (x applied load 4000/-4000 N)'])
    print('DONE', name, 'lambda1 %.4g' % ev[0])


def selftest():
    # check column solved with Abaqus: Euler 149.71
    b = os.path.join(HERE, '..', 'p7_buckle', 'bench', 'bench_euler.dat')
    assert abs(eigenvalues(b)[0] / 149.71 - 1.0) < 0.01 and len(eigenvalues(b)) == 5
    # sphere average of a uniform field is that value; the peak outside the margin is ignored
    g = np.arange(0.25, 10, 0.5)
    c = np.array([[x, y, z] for x in g for y in g for z in g])
    s = np.full(len(c), 100.0)
    s[0] = 999.0
    r = sub_stats(c, np.ones(len(c), bool), [0, 10, 0, 10, 0, 10], s, np.full(len(c), 100.0))
    assert r['raw_max_MPa'] == 100.0 and all(a[1] == 100.0 for a in r['vol_avg'])
    # known answers from the solved final-cycle runs
    ids = untied_nodes(os.path.join(R, '04_Simulations_Tier1', 'final_diamond_graded_24_36.dat'))
    assert len(ids) == 11, len(ids)
    deck = os.path.join(R, '04_Simulations_Tier1', 'final_diamond_graded_24_36.inp')
    assert len(node_xyz(deck, ids)) == 11
    o = read_sub(os.path.join(R, '05_Verification_Tier2', 'sub_h020_box7_c3d8'),
                 os.path.join(HERE, '..', 'p2_submodels', 'c9_grad_h020_box7_meta.npz'))
    print(o)
    assert abs(o['raw_max_MPa'] - 665.38) < 0.01 and abs(o['p999_MPa'] - 509.49) < 0.01
    print('SELFTEST PASSED')


if __name__ == '__main__':
    a = sys.argv[1:]
    opt = {}
    for key in ('--meta', '--name'):
        if key in a:
            i = a.index(key)
            opt[key] = a[i + 1]
            del a[i:i + 2]
    if a[0] == 'selftest':
        selftest()
    elif a[0] == 'buckle':
        do_buckle(a[1], opt.get('--name'))
    elif a[0] == 'sub':
        do_sub(os.path.abspath(a[1]), opt.get('--meta'), opt.get('--name'))
    else:
        assert a[0] == 'global'
        do_global(a[1], a[2], a[3], opt.get('--name'))
