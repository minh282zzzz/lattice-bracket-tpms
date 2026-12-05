from __future__ import division, print_function
import glob
import json
import math
import os
import odbAccess

E_S = 113763.0
NU_S = 0.35
G_S = E_S / (2.0 * (1.0 + NU_S))
SY_S = 882.528
EPS = 0.005
MARGIN = 0.5
FALLBACK_META = {'rve_gyroid_041': {'L': 4.0, 'ncell': 2, 'rho_achieved': 0.4059}}
EXISTING_GYROID_NAMES = (
    'rve_gyroid_025',
    'rve_gyroid_041',
    'rve_gyroid_060',
    'rve_gyroid_080',
)


def r4(x):
    if x is None:
        return None
    return 0.0 if x == 0.0 else round(float(x), 3 - int(math.floor(math.log10(abs(x)))))


def load_meta(odb_path, name):
    stats_path = os.path.splitext(odb_path)[0] + '_stats.json'
    if os.path.isfile(stats_path):
        with open(stats_path, 'r') as f:
            return json.load(f)
    if name in FALLBACK_META:
        return FALLBACK_META[name]
    raise IOError('Missing stats JSON: ' + stats_path)


def find_z1_set(assembly):
    for nsets in [assembly.nodeSets] + [i.nodeSets for i in assembly.instances.values()]:
        for key in nsets.keys():
            if key.upper() == 'Z1':
                return nsets[key]
    raise KeyError('Node set Z1 not found')


def get_instance(assembly):
    if 'PART-1-1' in assembly.instances:
        return assembly.instances['PART-1-1']
    instances = list(assembly.instances.values())
    if not instances:
        raise RuntimeError('No part instances found in ODB')
    return instances[0]


def infer_type(name, meta):
    if 'type' in meta and meta['type']:
        return str(meta['type']).lower()
    parts = name.split('_')
    if len(parts) >= 2:
        return parts[1].lower()
    return 'unknown'


def analyze_odb(odb_path):
    name = os.path.splitext(os.path.basename(odb_path))[0]
    meta = load_meta(odb_path, name)
    tpms_type = infer_type(name, meta)
    side = float(meta['L']) * float(meta['ncell'])
    rho = float(meta['rho_achieved'])
    hi = side - MARGIN

    odb = odbAccess.openOdb(odb_path, readOnly=True)
    try:
        step_names = list(odb.steps.keys())
        is_shear = (
            str(meta.get('load', '')).lower() == 'shear'
            or name.endswith('_shear')
            or ('SHEAR' in step_names and 'COMPRESS' not in step_names)
        )

        z1_set = find_z1_set(odb.rootAssembly)

        if is_shear:
            step_key = 'SHEAR' if 'SHEAR' in odb.steps else step_names[-1]
            frame = odb.steps[step_key].frames[-1]
            rf_vals = frame.fieldOutputs['RF'].getSubset(region=z1_set).values
            rf1 = abs(sum(float(v.data[0]) for v in rf_vals))
            tau_macro = rf1 / (side * side)
            g_star = rf1 / (side * side * EPS)
            return {
                'name': name,
                'type': tpms_type,
                'load': 'shear',
                'source': 'rve_sweep',
                'rho': r4(rho),
                'RF1_N': r4(rf1),
                'tau_macro': r4(tau_macro),
                'G_star_MPa': r4(g_star),
                'G_over_Gs': r4(g_star / G_S),
                'G_over_rho': r4(g_star / rho),
            }

        step_key = 'COMPRESS' if 'COMPRESS' in odb.steps else step_names[-1]
        frame = odb.steps[step_key].frames[-1]
        rf_vals = frame.fieldOutputs['RF'].getSubset(region=z1_set).values
        rf3 = abs(sum(float(v.data[2]) for v in rf_vals))
        sigma_macro = rf3 / (side * side)
        e_star = sigma_macro / EPS

        s_field = frame.fieldOutputs['S']
        if hasattr(odbAccess, 'INTEGRATION_POINT'):
            s_field = s_field.getSubset(position=odbAccess.INTEGRATION_POINT)
        vm_sum, vm_cnt = {}, {}
        for v in s_field.values:
            el = v.elementLabel
            vm_sum[el] = vm_sum.get(el, 0.0) + float(v.mises)
            vm_cnt[el] = vm_cnt.get(el, 0) + 1

        inst = get_instance(odb.rootAssembly)
        coords = dict((n.label, n.coordinates) for n in inst.nodes)
        interior_vm = []
        for elem in inst.elements:
            if elem.label not in vm_sum:
                continue
            conn = elem.connectivity
            nc = len(conn)
            cx = sum(coords[nid][0] for nid in conn) / nc
            cy = sum(coords[nid][1] for nid in conn) / nc
            cz = sum(coords[nid][2] for nid in conn) / nc
            if MARGIN <= cx <= hi and MARGIN <= cy <= hi and MARGIN <= cz <= hi:
                interior_vm.append(vm_sum[elem.label] / vm_cnt[elem.label])
    finally:
        odb.close()

    if not interior_vm:
        raise RuntimeError('No interior elements found')
    interior_vm.sort()
    n = len(interior_vm)
    vm_q = {
        'max': interior_vm[-1],
        'p999': interior_vm[int(0.999 * (n - 1))],
        'p99': interior_vm[int(0.99 * (n - 1))],
        'p95': interior_vm[int(0.95 * (n - 1))],
    }
    sy_q = dict((k, sigma_macro * SY_S / v) for k, v in vm_q.items())
    rel_p99 = sy_q['p99'] / SY_S
    eps_y = sy_q['max'] / e_star
    eps_y_p99 = sy_q['p99'] / e_star
    return {
        'name': name,
        'type': tpms_type,
        'load': 'z',
        'source': 'rve_sweep',
        'rho': r4(rho),
        'n_interior': n,
        'RF3_N': r4(rf3),
        'sigma_macro': r4(sigma_macro),
        'E_star_MPa': r4(e_star),
        'E_over_Es': r4(e_star / E_S),
        'E_over_rho': r4(e_star / rho),
        'vm_max': r4(vm_q['max']),
        'vm_p999': r4(vm_q['p999']),
        'vm_p99': r4(vm_q['p99']),
        'vm_p95': r4(vm_q['p95']),
        'sigma_y_max': r4(sy_q['max']),
        'sigma_y_p999': r4(sy_q['p999']),
        'sigma_y_p99': r4(sy_q['p99']),
        'sigma_y_p95': r4(sy_q['p95']),
        'eps_y': r4(eps_y),
        'eps_y_p99': r4(eps_y_p99),
        'sigma_y_over_rho': r4(sy_q['max'] / rho),
        'sigma_y_p99_over_sy_s': r4(rel_p99),
        'C2': r4(rel_p99 / (rho ** 1.5)),
    }


def load_existing_gyroid_results(sweep_dir):
    rve_check_dir = os.path.normpath(os.path.join(sweep_dir, '..', 'rve_check'))
    bench_path = os.path.join(rve_check_dir, 'rve_benchmark_summary.json')
    strength_path = os.path.join(rve_check_dir, 'rve_strength_summary.json')
    if not (os.path.isfile(bench_path) and os.path.isfile(strength_path)):
        print('WARNING: missing rve_check summary JSONs in %s' % rve_check_dir)
        return []

    with open(bench_path, 'r') as f:
        bench_by_name = dict((row['name'], row) for row in json.load(f))
    with open(strength_path, 'r') as f:
        strength_by_name = dict((row['name'], row) for row in json.load(f))

    rows = []
    for name in EXISTING_GYROID_NAMES:
        if name not in bench_by_name or name not in strength_by_name:
            print('WARNING: missing %s in rve_check summaries' % name)
            continue
        b = bench_by_name[name]
        s = strength_by_name[name]
        rho = float(s['rho'])
        e_star = float(b['E_star_MPa'])
        sy_max = float(s['sigma_y_max'])
        sy_p99 = float(s['sigma_y_p99'])
        rows.append({
            'name': name,
            'type': str(b.get('type', 'gyroid')).lower(),
            'load': 'z',
            'source': 'rve_check',
            'rho': r4(rho),
            'n_interior': s.get('n_interior'),
            'RF3_N': r4(b.get('RF3_N')) if b.get('RF3_N') is not None else None,
            'sigma_macro': r4(s['sigma_macro']),
            'E_star_MPa': r4(e_star),
            'E_over_Es': r4(e_star / E_S),
            'E_over_rho': r4(e_star / rho),
            'vm_max': r4(s['vm_max']),
            'vm_p999': r4(s['vm_p999']),
            'vm_p99': r4(s['vm_p99']),
            'vm_p95': r4(s['vm_p95']),
            'sigma_y_max': r4(sy_max),
            'sigma_y_p999': r4(s['sigma_y_p999']),
            'sigma_y_p99': r4(sy_p99),
            'sigma_y_p95': r4(s['sigma_y_p95']),
            'eps_y': r4(sy_max / e_star),
            'eps_y_p99': r4(sy_p99 / e_star),
            'sigma_y_over_rho': r4(sy_max / rho),
            'sigma_y_p99_over_sy_s': r4(s['sigma_y_p99_over_sy_s']),
            'C2': r4(s['C2']),
        })
    return rows


def find_matching_z_e_star(z_rows, tpms_type, target_rho):
    best = None
    best_diff = 1e9
    for row in z_rows:
        if row['type'] == tpms_type:
            diff = abs(float(row['rho']) - float(target_rho))
            if diff < best_diff and diff <= 0.05:
                best_diff = diff
                best = float(row['E_star_MPa'])
    return best


def write_markdown(md_path, z_rows, shear_rows):
    lines = [
        '# TPMS RVE Sweep Summary',
        '',
        'Material: Ti-6Al-4V (`E_s = 113763 MPa`, `nu_s = 0.35`, `G_s = %.1f MPa`, `sigma_y,s = 882.528 MPa`).' % G_S,
        'Applied macro strain: `0.005`; interior stress margin: `0.5 mm`.',
        '',
        '## Uniaxial Compression (Ranked by `eps_y = sigma_y_max / E*`)',
        '',
        '| Rank | Name | Type | Source | rho | E* (MPa) | sigma_y_max (MPa) | eps_y (%) | sigma_y/rho (MPa) | sigma_y_p99 (MPa) | E*/rho (MPa) |',
        '| ---: | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |',
    ]
    for idx, row in enumerate(z_rows, 1):
        lines.append(
            '| %d | %s | %s | %s | %.4f | %.1f | %.2f | %.4f | %.2f | %.2f | %.1f |' % (
                idx,
                row['name'],
                row['type'],
                row['source'],
                float(row['rho']),
                float(row['E_star_MPa']),
                float(row['sigma_y_max']),
                float(row['eps_y']) * 100.0,
                float(row['sigma_y_over_rho']),
                float(row['sigma_y_p99']),
                float(row['E_over_rho']),
            )
        )

    lines.extend([
        '',
        '## Simple Shear (`G* = RF1 / (side^2 * 0.005)`)',
        '',
        '| Name | Type | rho | RF1 (N) | G* (MPa) | G*/G_s | G*/rho (MPa) | G*/E* (rho~0.40) |',
        '| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |',
    ])
    for row in shear_rows:
        e_match = find_matching_z_e_star(z_rows, row['type'], row['rho'])
        g_over_e = ('%.4f' % (float(row['G_star_MPa']) / e_match)) if e_match else 'n/a'
        lines.append(
            '| %s | %s | %.4f | %.1f | %.1f | %.4f | %.1f | %s |' % (
                row['name'],
                row['type'],
                float(row['rho']),
                float(row['RF1_N']),
                float(row['G_star_MPa']),
                float(row['G_over_Gs']),
                float(row['G_over_rho']),
                g_over_e,
            )
        )

    lines.append('')
    with open(md_path, 'w') as f:
        f.write('\n'.join(lines))


def main():
    sweep_dir = os.getcwd()
    z_rows = []
    shear_rows = []

    for odb_path in sorted(glob.glob(os.path.join(sweep_dir, 'rve_*.odb'))):
        try:
            res = analyze_odb(odb_path)
            if res['load'] == 'shear':
                shear_rows.append(res)
            else:
                z_rows.append(res)
        except Exception as exc:
            print('WARNING: skipping %s (%s)' % (os.path.basename(odb_path), exc))

    existing_names = set(r['name'] for r in z_rows)
    for row in load_existing_gyroid_results(sweep_dir):
        if row['name'] not in existing_names:
            z_rows.append(row)

    z_rows.sort(key=lambda r: float(r['eps_y']), reverse=True)
    shear_rows.sort(key=lambda r: (r['type'], float(r['rho'])))

    summary = {
        'material': {
            'name': 'TI64',
            'E_s_MPa': E_S,
            'nu_s': NU_S,
            'G_s_MPa': r4(G_S),
            'sigma_y_s_MPa': SY_S,
            'eps_applied': EPS,
            'margin_mm': MARGIN,
        },
        'z_compression': z_rows,
        'shear': shear_rows,
    }

    json_path = os.path.join(sweep_dir, 'rve_sweep_summary.json')
    with open(json_path, 'w') as f:
        json.dump(summary, f, indent=2)

    md_path = os.path.join(sweep_dir, 'RVE_SWEEP.md')
    write_markdown(md_path, z_rows, shear_rows)

    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
