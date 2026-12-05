# -*- coding: utf-8 -*-
"""Shared Abaqus ODB + DAT verification post-processor for P2, P3, and P4.
Run via: abaqus python extract_results_L10.py <job_prefix_path> [--out json_path]
Example: abaqus python extract_results_L10.py D:\...\p2_load_tie\p2_distload_tie060
"""
from __future__ import print_function
import json
import math
import os
import re
import sys
import numpy as np
from odbAccess import openOdb

YIELD_MPA = 882.528
DENSITY_T_PER_MM3 = 4.43e-9
FORCE_VEC = np.array([4000.0, 0.0, -4000.0], dtype=np.float64)
FORCE_MAG = float(np.linalg.norm(FORCE_VEC))
F_DIR = FORCE_VEC / FORCE_MAG
RP_CENTER = np.array([111.0, 0.0, 14.0], dtype=np.float64)


def bad_float(x):
    return math.isnan(x) or math.isinf(x)


def extract_stress_stats(instance, s_field):
    sub = s_field.getSubset(region=instance)
    vals = sub.values
    # Build node coord lookup on instance
    ncoords = {}
    for nd in instance.nodes:
        c = nd.coordinates
        ncoords[nd.label] = (float(c[0]), float(c[1]), float(c[2]))
    ecent = {}
    for el in instance.elements:
        pts = [ncoords[nid] for nid in el.connectivity if nid in ncoords]
        if pts:
            ecent[el.label] = (
                sum(p[0] for p in pts) / len(pts),
                sum(p[1] for p in pts) / len(pts),
                sum(p[2] for p in pts) / len(pts),
            )

    el_max = {}
    ip_records = []
    n_nan = 0
    for v in vals:
        m = float(v.mises)
        if bad_float(m):
            n_nan += 1
            continue
        el = int(v.elementLabel)
        ip = int(v.integrationPoint)
        if (el not in el_max) or (m > el_max[el]):
            el_max[el] = m
        ip_records.append((m, el, ip))

    ip_records.sort(reverse=True, key=lambda t: t[0])
    top_hits = []
    for m, el, ip in ip_records[:15]:
        cen = ecent.get(el, (0.0, 0.0, 0.0))
        top_hits.append({
            'mises_MPa': round(m, 4),
            'element': el,
            'ip': ip,
            'approx_xyz': [round(cen[0], 3), round(cen[1], 3), round(cen[2], 3)],
        })

    arr = np.array(list(el_max.values()), dtype=np.float64)
    el_count = int(len(arr))
    max_ip = float(ip_records[0][0]) if ip_records else 0.0
    p999 = float(np.percentile(arr, 99.9)) if el_count else 0.0
    p99 = float(np.percentile(arr, 99.0)) if el_count else 0.0
    sf_raw = YIELD_MPA / max_ip if max_ip > 0 else 999.0
    sf_p999 = YIELD_MPA / p999 if p999 > 0 else 999.0
    below_15 = int((arr > (YIELD_MPA / 1.5)).sum())
    below_165 = int((arr > (YIELD_MPA / 1.65)).sum())
    return {
        'elem_count': el_count,
        'ip_count': len(vals),
        'nan_or_inf_ips': n_nan,
        'max_ip_mises_MPa': round(max_ip, 4),
        'p999_elmax_MPa': round(p999, 4),
        'p99_elmax_MPa': round(p99, 4),
        'SF_raw': round(sf_raw, 4),
        'SF_p999': round(sf_p999, 4),
        'elems_below_SF_1_5': below_15,
        'elems_below_SF_1_65': below_165,
        'peak': top_hits[0] if top_hits else None,
        'top15_ips': top_hits,
    }


def parse_dat(dat_path):
    res = {
        'exists': os.path.exists(dat_path),
        'errors': None,
        'warnings': None,
        'tie_missing_intersection_msgs': 0,
        'tie_unmatched_nodes': 0,
        'min_memory_mb': None,
        'wallclock_s': None,
        'total_cpu_s': None,
    }
    if not res['exists']:
        return res
    txt = open(dat_path, 'r').read()
    m_err = re.findall(r'THERE ARE\s+(\d+)\s+WARNINGS?\s+AND\s+(\d+)\s+ERRORS?', txt, re.I)
    if m_err:
        res['warnings'] = sum(int(a) for a, _ in m_err)
        res['errors'] = sum(int(b) for _, b in m_err)
    else:
        m_w = re.findall(r'WITH\s+(\d+)\s+WARNING MESSAGES', txt, re.I)
        if m_w:
            res['warnings'] = int(m_w[-1])
        m_e = re.findall(r'(\d+)\s+ERROR MESSAGES', txt, re.I)
        if m_e:
            res['errors'] = int(m_e[-1])
    m_unm = re.search(r'(\d+)\s+nodes are either missing intersection', txt, re.I)
    if m_unm:
        res['tie_unmatched_nodes'] = int(m_unm.group(1))
    n_miss_msg = 0
    for ln in txt.splitlines():
        up = ln.upper()
        if '***WARNING' in up and ('TIE' in up or 'INTERSECTION' in up or 'OVERCLOSURE' in up or 'NOT BE TIED' in up):
            n_miss_msg += 1
    res['tie_missing_intersection_msgs'] = n_miss_msg
    m_mem = re.search(r'MINIMUM MEMORY\s+MEMORY TO\s*\n\s*REQUIRED\s+MINIMIZE I/O\s*\n\s*\(MB\)\s+\(MB\)\s*\n\s*\n\s*\d+\s+(\d+)\s+(\d+)', txt, re.I)
    if m_mem:
        res['min_memory_mb'] = float(m_mem.group(1))
        res['mem_min_io_mb'] = float(m_mem.group(2))
    m_cpu = re.findall(r'TOTAL CPU TIME \(SEC\)\s*=\s*([0-9.]+)', txt, re.I)
    if m_cpu:
        res['total_cpu_s'] = sum(float(x) for x in m_cpu)
    m_wall = re.findall(r'WALLCLOCK TIME \(SEC\)\s*=\s*([0-9.]+)', txt, re.I)
    if m_wall:
        res['wallclock_s'] = sum(float(x) for x in m_wall)
    return res


def parse_applied_load_from_inp(inp_path, asm):
    """Return exact applied F_sum and M_sum about origin from the .inp Cload section."""
    if not os.path.exists(inp_path):
        f = FORCE_VEC
        m = np.cross(RP_CENTER, f)
        return f, m, 'analytic_RP_default'
    txt = open(inp_path, 'r').read()
    if re.search(r'^\*Dsload\b', txt, re.M | re.I):
        f = FORCE_VEC.copy()
        return f, np.cross(RP_CENTER, f), 'dsload_trvec_RING_SURF'
    m_cload = re.search(r'\*Cload\s*\n([^*]+)', txt, re.I)
    if not m_cload:
        f = FORCE_VEC
        return f, np.cross(RP_CENTER, f), 'analytic_RP_fallback'
    lines = [ln.strip() for ln in m_cload.group(1).strip().splitlines() if ln.strip() and not ln.strip().startswith('**')]
    f_map = {}
    for ln in lines:
        parts = [p.strip() for p in ln.split(',')]
        nset_ref = parts[0]
        dof = int(parts[1])
        val = float(parts[2])
        f_map.setdefault(nset_ref.upper(), np.zeros(3))
        f_map[nset_ref.upper()][dof - 1] += val

    f_tot = np.zeros(3)
    m_tot = np.zeros(3)
    mode = ','.join(sorted(f_map.keys()))
    for nset_key, fv in f_map.items():
        if nset_key == 'RP_LOAD':
            nd_list = asm.nodeSets['RP_LOAD'].nodes if 'RP_LOAD' in asm.nodeSets else []
            if len(nd_list):
                pos = np.array(nd_list[0].coordinates, dtype=np.float64)
            else:
                pos = RP_CENTER
            f_tot += fv
            m_tot += np.cross(pos, fv)
        elif 'RING_NODES' in nset_key:
            inst_n, s_n = nset_key.split('.')
            nodes = asm.instances[inst_n].nodeSets[s_n].nodes
            for nd in nodes:
                pos = np.array(nd.coordinates, dtype=np.float64)
                f_tot += fv
                m_tot += np.cross(pos, fv)
    return f_tot, m_tot, mode


def analyze_job(prefix):
    odb_path = prefix + '.odb'
    inp_path = prefix + '.inp'
    dat_path = prefix + '.dat'
    odb = openOdb(odb_path, readOnly=True)
    asm = odb.rootAssembly
    step_name = list(odb.steps.keys())[-1]
    step = odb.steps[step_name]
    fr0 = step.frames[0]
    fr1 = step.frames[-1]

    out = {
        'job': os.path.basename(prefix),
        'odb_path': odb_path,
        'odb_meta': {
            'step': step_name,
            'frame_count': len(step.frames),
            'final_increment': int(fr1.incrementNumber),
            'final_step_time': float(fr1.frameValue),
            'completed': abs(float(fr1.frameValue) - 1.0) < 1e-6,
        },
        'dat_summary': parse_dat(dat_path),
    }

    # Volumes & ELSE
    vol_info = {}
    else_info = {}
    tot_vol_inc0 = 0.0
    tot_vol_inc1 = 0.0
    tot_else = 0.0
    for inst_name in sorted(asm.instances.keys()):
        inst = asm.instances[inst_name]
        v0 = sum(float(v.data) for v in fr0.fieldOutputs['EVOL'].getSubset(region=inst).values) if 'EVOL' in fr0.fieldOutputs else 0.0
        v1 = sum(float(v.data) for v in fr1.fieldOutputs['EVOL'].getSubset(region=inst).values) if 'EVOL' in fr1.fieldOutputs else 0.0
        e1 = sum(float(v.data) for v in fr1.fieldOutputs['ELSE'].getSubset(region=inst).values) if 'ELSE' in fr1.fieldOutputs else 0.0
        vol_info[inst_name] = {'inc0_mm3': round(v0, 4), 'inc1_mm3': round(v1, 4), 'mass_kg': round(v0 * DENSITY_T_PER_MM3 * 1000.0, 6)}
        else_info[inst_name] = round(e1, 4)
        tot_vol_inc0 += v0
        tot_vol_inc1 += v1
        tot_else += e1
    vol_info['TOTAL_mm3'] = round(tot_vol_inc0, 4)
    vol_info['TOTAL_mass_kg'] = round(tot_vol_inc0 * DENSITY_T_PER_MM3 * 1000.0, 6)
    else_info['TOTAL_mJ'] = round(tot_else, 4)
    for k_i in list(else_info.keys()):
        if k_i != 'TOTAL_mJ' and tot_else > 0:
            else_info[k_i + '_share_pct'] = round(100.0 * else_info[k_i] / tot_else, 3)
    out['volume_mass'] = vol_info
    out['strain_energy_ELSE_mJ'] = else_info

    # History ALLSE / ALLWK
    hist = {}
    for hk, hreg in step.historyRegions.items():
        for vname in ('ALLSE', 'ALLWK'):
            if vname in hreg.historyOutputs:
                data = hreg.historyOutputs[vname].data
                if data:
                    hist[vname] = round(float(data[-1][1]), 4)
    out['history_energy_mJ'] = hist

    # Statics Equilibrium
    f_app, m_app, load_mode = parse_applied_load_from_inp(inp_path, asm)
    rf_bolt = np.zeros(3, dtype=np.float64)
    m_bolt = np.zeros(3, dtype=np.float64)
    max_rf_outside = 0.0
    bolt_labels = set()
    if 'SKIN-1' in asm.instances and 'BOLT_NODES' in asm.instances['SKIN-1'].nodeSets:
        bolt_labels = set(nd.label for nd in asm.instances['SKIN-1'].nodeSets['BOLT_NODES'].nodes)
    rf_field = fr1.fieldOutputs['RF']
    ncoord_cache = {}
    for inst_n, inst in asm.instances.items():
        ncoord_cache[inst_n] = {nd.label: nd.coordinates for nd in inst.nodes}
    asm_ncache = {nd.label: nd.coordinates for nd in asm.nodes}
    rp_rf = None
    for v in rf_field.values:
        vec = np.array([float(v.data[0]), float(v.data[1]), float(v.data[2])], dtype=np.float64)
        inst_n = v.instance.name if v.instance is not None else 'ASSEMBLY'
        lbl = int(v.nodeLabel)
        if inst_n == 'SKIN-1' and lbl in bolt_labels:
            pos = np.array(ncoord_cache[inst_n][lbl], dtype=np.float64)
            rf_bolt += vec
            m_bolt += np.cross(pos, vec)
        elif inst_n == 'ASSEMBLY' and lbl == 99999999:
            rp_rf = vec.tolist()
        else:
            vm = float(np.linalg.norm(vec))
            if vm > max_rf_outside:
                max_rf_outside = vm

    f_res = f_app + rf_bolt
    m_res = m_app + m_bolt
    out['statics'] = {
        'load_mode': load_mode,
        'F_applied_N': [round(x, 4) for x in f_app],
        'RF_bolt_sum_N': [round(x, 4) for x in rf_bolt],
        'F_rel_error': float(np.linalg.norm(f_res) / max(np.linalg.norm(f_app), 1e-12)),
        'M_applied_Nmm': [round(x, 4) for x in m_app],
        'M_reaction_Nmm': [round(x, 4) for x in m_bolt],
        'M_rel_error': float(np.linalg.norm(m_res) / max(np.linalg.norm(m_app), 1e-12)),
        'max_RF_outside_bolt_N': float(max_rf_outside),
        'RP_LOAD_RF_N': rp_rf,
    }

    # Kinematics
    u_field = fr1.fieldOutputs['U']
    max_u = -1.0
    max_u_info = {}
    for v in u_field.values:
        mag = float(v.magnitude)
        if mag > max_u:
            max_u = mag
            inst_n = v.instance.name if v.instance is not None else 'ASSEMBLY'
            pos = ncoord_cache[inst_n][v.nodeLabel] if inst_n in ncoord_cache else asm_ncache.get(v.nodeLabel, (0, 0, 0))
            max_u_info = {
                'instance': inst_n,
                'nodeLabel': int(v.nodeLabel),
                'xyz_mm': [round(float(c), 4) for c in pos],
                'U_mag_mm': round(mag, 6),
                'U_vec_mm': [round(float(x), 6) for x in v.data],
            }
    kin = {'global_max_U': max_u_info}
    if 'SKIN-1' in asm.instances and 'RING_NODES' in asm.instances['SKIN-1'].nodeSets:
        ring_set = asm.instances['SKIN-1'].nodeSets['RING_NODES']
        u_ring = np.array([[float(v.data[0]), float(v.data[1]), float(v.data[2])] for v in u_field.getSubset(region=ring_set).values])
        u_mean = u_ring.mean(axis=0)
        u_proj = float(np.dot(u_mean, F_DIR))
        kin['ring_node_count'] = int(len(u_ring))
        kin['ring_mean_U_vec_mm'] = [round(float(x), 6) for x in u_mean]
        kin['mean_ring_U_along_F_mm'] = round(u_proj, 6)
        kin['stiffness_k_N_per_mm'] = round(FORCE_MAG / u_proj, 4) if u_proj > 0 else 0.0
    if 'RP_LOAD' in asm.nodeSets:
        u_rp_vals = u_field.getSubset(region=asm.nodeSets['RP_LOAD']).values
        if u_rp_vals:
            ur = np.array([float(x) for x in u_rp_vals[0].data[:3]])
            u_rp_proj = float(np.dot(ur, F_DIR))
            kin['RP_LOAD_U_vec_mm'] = [round(float(x), 6) for x in ur]
            kin['RP_LOAD_U_along_F_mm'] = round(u_rp_proj, 6)
            kin['RP_LOAD_k_N_per_mm'] = round(FORCE_MAG / u_rp_proj, 4) if u_rp_proj > 0 else 0.0
    out['kinematics'] = kin

    # Stress & SF per instance
    stress = {}
    s_field = fr1.fieldOutputs['S']
    for inst_name in sorted(asm.instances.keys()):
        stress[inst_name] = extract_stress_stats(asm.instances[inst_name], s_field)
    out['stress_and_sf'] = stress

    odb.close()
    return out


def main():
    args = sys.argv[1:]
    if not args:
        print('Usage: abaqus python extract_results_L10.py <job_prefix> [--out path.json]')
        sys.exit(1)
    prefix = args[0]
    if prefix.endswith('.odb'):
        prefix = prefix[:-4]
    out_json = prefix + '_verify.json'
    if '--out' in args:
        out_json = args[args.index('--out') + 1]
    res = analyze_job(prefix)
    with open(out_json, 'w') as fp:
        json.dump(res, fp, indent=2)
    print('Wrote %s' % out_json)
    print('  completed=%s | mass=%.6f kg | F_err=%.2e | M_err=%.2e' % (
        res['odb_meta']['completed'],
        res['volume_mass']['TOTAL_mass_kg'],
        res['statics']['F_rel_error'],
        res['statics']['M_rel_error'],
    ))
    print('  k_ring=%.2f N/mm | maxU=%.4f mm | tie_msgs=%d (listed_nodes=%d)' % (
        res['kinematics'].get('stiffness_k_N_per_mm', 0.0),
        res['kinematics']['global_max_U']['U_mag_mm'],
        res['dat_summary']['tie_missing_intersection_msgs'],
        res['dat_summary'].get('tie_listed_node_count', 0),
    ))
    for inst_n, st in sorted(res['stress_and_sf'].items()):
        print('  %s: elems=%d max=%.2f MPa (SF=%.4f) p99.9=%.2f (SF=%.4f) <1.5=%d' % (
            inst_n, st['elem_count'], st['max_ip_mises_MPa'], st['SF_raw'],
            st['p999_elmax_MPa'], st['SF_p999'], st['elems_below_SF_1_5'],
        ))


if __name__ == '__main__':
    main()
