
import json, math, os
import numpy as np
from odbAccess import openOdb

BENCH_DIR = r"D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond_verification_20261202\p3_stress_element\thinwall_bench"
OUT_JSON = r"D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_final_20261202\05_Verification_Tier2\thinwall_bench_results.json"
manifest = json.load(open(os.path.join(BENCH_DIR, 'bench_manifest.json')))
out = []
for c in manifest:
    jname = str(c['job'])
    odb = openOdb(str(os.path.join(BENCH_DIR, jname + '.odb')), readOnly=True)
    step = odb.steps[list(odb.steps.keys())[-1]]
    fr = step.frames[-1]
    inst = odb.rootAssembly.instances['PART-1-1']
    # Tip deflection (average U3 on TIP_N)
    u3_tip = [float(v.data[2]) for v in fr.fieldOutputs['U'].getSubset(region=inst.nodeSets['TIP_N']).values]
    w_tip_mean = sum(u3_tip) / len(u3_tip)
    # Root reaction sum RF3
    rf3_root = sum(float(v.data[2]) for v in fr.fieldOutputs['RF'].getSubset(region=inst.nodeSets['ROOT']).values)
    # Max S11 magnitude near mid-span x in [1.8, 2.7] mm (elements far from root & tip)
    ncoords = {nd.label: nd.coordinates for nd in inst.nodes}
    mid_elems = set()
    for el in inst.elements:
        xs = [ncoords[nid][0] for nid in el.connectivity if nid in ncoords]
        cx = sum(xs) / len(xs)
        if 1.8 <= cx <= 2.7:
            mid_elems.add(el.label)
    s11_mid_max = 0.0
    for v in fr.fieldOutputs['S'].getSubset(region=inst).values:
        if v.elementLabel in mid_elems:
            val = abs(float(v.data[0]))
            if val > s11_mid_max:
                s11_mid_max = val
    odb.close()
    w_ref = c['ref']['w_timoshenko_mm']
    sig_ref = c['ref']['sigma_xx_midspan_outer_MPa']
    out.append({
        'job': jname,
        't_mm': c['t_mm'],
        'etype': c['etype'],
        'nz': c['nz'],
        'p_tip_N': c['p_tip_N'],
        'rf3_root_N': round(rf3_root, 6),
        'w_tip_mm': round(w_tip_mean, 6),
        'w_timoshenko_mm': round(w_ref, 6),
        'w_err_vs_timo_pct': round(100.0 * (w_tip_mean - w_ref) / w_ref, 2),
        's11_mid_ip_max_MPa': round(s11_mid_max, 3),
        'sig_mid_outer_analytic_MPa': round(sig_ref, 3),
    })
json.dump(out, open(OUT_JSON, 'w'), indent=2)
print('Wrote', OUT_JSON, 'cases=', len(out))
