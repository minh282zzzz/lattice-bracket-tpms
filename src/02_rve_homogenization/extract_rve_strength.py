from __future__ import division, print_function
import glob, json, math, os
import odbAccess

SY_S = 882.528
MARGIN = 0.5
FALLBACK_META = {'rve_gyroid_041': {'L': 4.0, 'ncell': 2, 'rho_achieved': 0.4059}}


def r4(x):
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


def analyze_odb(odb_path):
    name = os.path.splitext(os.path.basename(odb_path))[0]
    meta = load_meta(odb_path, name)
    side = float(meta['L']) * float(meta['ncell'])
    rho, hi = float(meta['rho_achieved']), side - MARGIN

    odb = odbAccess.openOdb(odb_path, readOnly=True)
    try:
        frame = odb.steps['COMPRESS'].frames[-1]
        z1_set = find_z1_set(odb.rootAssembly)
        rf_vals = frame.fieldOutputs['RF'].getSubset(region=z1_set).values
        sigma_macro = abs(sum(float(v.data[2]) for v in rf_vals)) / (side * side)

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
    return {
        'name': name, 'rho': r4(rho), 'n_interior': n, 'sigma_macro': r4(sigma_macro),
        'vm_max': r4(vm_q['max']), 'vm_p999': r4(vm_q['p999']),
        'vm_p99': r4(vm_q['p99']), 'vm_p95': r4(vm_q['p95']),
        'sigma_y_max': r4(sy_q['max']), 'sigma_y_p999': r4(sy_q['p999']),
        'sigma_y_p99': r4(sy_q['p99']), 'sigma_y_p95': r4(sy_q['p95']),
        'sigma_y_p99_over_sy_s': r4(rel_p99), 'C2': r4(rel_p99 / (rho ** 1.5)),
    }


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    results = []
    for odb_path in sorted(glob.glob(os.path.join(base_dir, 'rve_*.odb'))):
        try:
            results.append(analyze_odb(odb_path))
        except Exception as exc:
            print('WARNING: skipping %s (%s)' % (os.path.basename(odb_path), exc))
    results.sort(key=lambda r: r['name'])
    out_path = os.path.join(base_dir, 'rve_strength_summary.json')
    with open(out_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
