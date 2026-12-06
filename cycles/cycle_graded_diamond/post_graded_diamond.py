# -*- coding: utf-8 -*-
"""Abaqus Python 2.7 ODB post-processor for standalone Graded Diamond cycle:
  abaqus python post_graded_diamond.py

Read-only ODB + .dat access; writes graded_diamond_results.json.
Extracts: mass (skin, lattice, total), ring U along F, stiffness k, max U,
SKIN-1 & LATTICE-1 von Mises stats (min/mean/p99/p99.9/max, SF_raw, SF_p99.9, SF_filtered),
top-5 hot voxels, |S13| p99 for skin & lattice, zone-wise lattice stats (hot/mid/base),
statics reaction equilibrium, and .dat distorted element counts.
"""
from __future__ import division, print_function

import json
import math
import os
import re
import numpy as np

OUT_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond'
STEM = os.path.join(OUT_DIR, 'graded_diamond_L10_h045')
DENSITY_T_PER_MM3 = 4.43e-9
YIELD_MPA = 882.528
FULL_FORCE_N = 5656.85424949
FORCE_VECTOR = np.array([4000.0, 0.0, -4000.0])
FORCE_DIRECTION = FORCE_VECTOR / np.linalg.norm(FORCE_VECTOR)


def sf(stress):
    return YIELD_MPA / stress if stress > 0.0 else None


def field_data(value):
    from abaqusConstants import DOUBLE_PRECISION
    return value.dataDouble if value.precision == DOUBLE_PRECISION else value.data


def grouped_stress(labels, vals, want_medians):
    if (labels[1:] < labels[:-1]).any():
        order = np.argsort(labels, kind='mergesort')
        labels, vals = labels[order], vals[order]
    starts = np.r_[0, np.flatnonzero(labels[1:] != labels[:-1]) + 1]
    maxima = np.maximum.reduceat(vals, starts)
    medians = None
    if want_medians:
        counts = np.diff(np.r_[starts, len(labels)])
        if (counts == counts[0]).all():
            medians = np.median(vals.reshape(len(starts), int(counts[0])), axis=1)
        else:
            ordered = vals[np.lexsort((vals, labels))]
            medians = (ordered[starts + (counts - 1) // 2] + ordered[starts + counts // 2]) * 0.5
    return labels[starts], maxima, medians


def isolated_spikes(corners, maxima, medians):
    nodes = corners.ravel()
    inc_med = np.repeat(medians, corners.shape[1])
    order = np.lexsort((inc_med, nodes))
    nodes, inc_med = nodes[order], inc_med[order]
    starts = np.r_[0, np.flatnonzero(nodes[1:] != nodes[:-1]) + 1]
    ends = np.r_[starts[1:], len(nodes)]
    counts = ends - starts
    nbr_max = np.repeat(inc_med[ends - 1], counts)
    nbr_max[ends - 1] = inc_med[np.maximum(ends - 2, starts)]
    nbr_max[starts[counts == 1]] = -np.inf
    orig = np.empty_like(nbr_max)
    orig[order] = nbr_max
    base = orig.reshape(corners.shape).max(axis=1)
    return np.isfinite(base) & (maxima > 1.5 * base)


def element_centroids_vec(instance, labels, corner_count):
    nodes = instance.nodes
    n_lab = np.fromiter((n.label for n in nodes), dtype=np.int64, count=len(nodes))
    n_xyz = np.array([n.coordinates for n in nodes], dtype=float)
    n_ord = np.argsort(n_lab)
    n_lab, n_xyz = n_lab[n_ord], n_xyz[n_ord]

    elems = instance.elements
    e_lab = np.fromiter((e.label for e in elems), dtype=np.int64, count=len(elems))
    e_conn = np.array([e.connectivity[:corner_count] for e in elems], dtype=np.int64)
    e_ord = np.argsort(e_lab)
    e_lab, e_conn = e_lab[e_ord], e_conn[e_ord]

    e_idx = np.searchsorted(e_lab, labels)
    c_nodes = e_conn[e_idx]
    c_idx = np.searchsorted(n_lab, c_nodes)
    pts = n_xyz[c_idx]
    return pts.mean(axis=1), e_conn


def instance_volume(frame, instance, mesh_labels, h_mm, half_factor):
    if 'EVOL' in frame.fieldOutputs:
        values = frame.fieldOutputs['EVOL'].getSubset(region=instance).values
        if len(values):
            rec = np.fromiter(
                ((v.elementLabel, float(field_data(v))) for v in values),
                dtype=[('label', np.int64), ('vol', np.float64)],
                count=len(values),
            )
            order = np.argsort(rec['label'])
            if np.array_equal(rec['label'][order], mesh_labels):
                return float(rec['vol'].sum()), 'EVOL'
    return float(len(mesh_labels)) * (h_mm ** 3), 'count*h^3'


def parse_dat_distortion(dat_path):
    info = {'total_distorted': 0, 'skin_distorted': 0, 'lattice_distorted': 0, 'errors': 0, 'warnings': 0}
    if not os.path.isfile(dat_path):
        return info
    txt = open(dat_path, 'r').read()
    info['errors'] = len(re.findall(r'\*\*\*ERROR', txt))
    info['warnings'] = len(re.findall(r'\*\*\*WARNING', txt))
    for m in re.finditer(r'(\d+)\s+elements\s+have\s+been\s+defined.*?distorted', txt, re.I | re.S):
        info['total_distorted'] = int(m.group(1))
    skin_hits = re.findall(r'SKIN-1\.\d+', txt)
    lat_hits = re.findall(r'LATTICE-1\.\d+', txt)
    m_dist = re.search(r'(\d+)\s+ELEMENT[S]?\s+ARE\s+DISTORTED|ELEMENT\s+QUALITY.*?(\d+)\s+ELEMENTS', txt, re.I)
    # Count explicit Abaqus distortion warning element lines
    dist_skin_elems = set()
    dist_lat_elems = set()
    in_dist_block = False
    for ln in txt.splitlines():
        if 'ELEMENTS ARE DISTORTED' in ln.upper() or 'IS DISTORTED' in ln.upper() or 'ASPECT RATIO' in ln.upper():
            in_dist_block = True
        elif ln.strip().startswith('***NOTE') or ln.strip().startswith('CHECK'):
            in_dist_block = False
        if in_dist_block:
            for m_s in re.findall(r'SKIN-1\.(\d+)', ln):
                dist_skin_elems.add(int(m_s))
            for m_l in re.findall(r'LATTICE-1\.(\d+)', ln):
                dist_lat_elems.add(int(m_l))
    if dist_skin_elems or dist_lat_elems:
        info['skin_distorted'] = len(dist_skin_elems)
        info['lattice_distorted'] = len(dist_lat_elems)
        info['total_distorted'] = len(dist_skin_elems) + len(dist_lat_elems)
    return info


def main():
    from odbAccess import openOdb
    from abaqusConstants import INTEGRATION_POINT, MISES

    with open(os.path.join(OUT_DIR, 'graded_diamond_stats.json'), 'r') as fp:
        stats = dict((str(k), v) for k, v in json.load(fp).items())
    h_mm = float(stats['h_mm'])
    mass_factor = (2.0 if stats.get('half_model', False) else 1.0) * DENSITY_T_PER_MM3 * 1000.0

    odb = openOdb(path=str(STEM + '.odb'), readOnly=True)
    try:
        step = odb.steps['Load']
        frame = step.frames[-1]
        assert frame.incrementNumber > 0, 'Incomplete load frame'
        instances = odb.rootAssembly.instances
        skin, lattice = instances['SKIN-1'], instances['LATTICE-1']

        # Displacements on RING_NODES and max U
        ring = skin.nodeSets['RING_NODES']
        ring_vals = frame.fieldOutputs['U'].getSubset(region=ring).values
        mean_u = math.fsum(float(np.dot(field_data(v), FORCE_DIRECTION)) for v in ring_vals) / len(ring_vals)
        max_u = 0.0
        for inst in (skin, lattice):
            u_vals = frame.fieldOutputs['U'].getSubset(region=inst).values
            mags = np.fromiter((v.magnitude for v in u_vals), dtype=float, count=len(u_vals))
            max_u = max(max_u, float(mags.max()))

        # Statics reaction equilibrium check on BOLT_NODES
        eq_check = {'available': False}
        if 'RF' in frame.fieldOutputs and 'BOLT_NODES' in skin.nodeSets:
            rf_vals = frame.fieldOutputs['RF'].getSubset(region=skin.nodeSets['BOLT_NODES']).values
            if len(rf_vals):
                rf_arr = np.array([field_data(v) for v in rf_vals], dtype=float)
                rf_sum = rf_arr.sum(axis=0)
                if stats.get('half_model', False):
                    rf_sum[0] *= 2.0
                    rf_sum[2] *= 2.0
                res_err = float(np.linalg.norm(rf_sum + FORCE_VECTOR) / np.linalg.norm(FORCE_VECTOR))
                eq_check = {
                    'available': True,
                    'sum_RF_N': [round(float(v), 2) for v in rf_sum],
                    'applied_F_N': [round(float(v), 2) for v in FORCE_VECTOR],
                    'relative_balance_error': round(res_err, 6),
                }

        # Stress & S13 extraction
        s_field = frame.fieldOutputs['S']
        comp_labels = [str(c) for c in s_field.componentLabels]
        s13_idx = comp_labels.index('S13') if 'S13' in comp_labels else 4

        # Skin statistics
        skin_vals = s_field.getSubset(region=skin, position=INTEGRATION_POINT, readOnly=True).values
        sk_rec = np.fromiter(
            ((v.elementLabel, v.mises, abs(float(field_data(v)[s13_idx]))) for v in skin_vals),
            dtype=[('lab', np.int64), ('vm', np.float64), ('s13', np.float64)],
            count=len(skin_vals),
        )
        sk_labs, sk_vm_max, sk_vm_med = grouped_stress(sk_rec['lab'], sk_rec['vm'], True)
        _, sk_s13_max, _ = grouped_stress(sk_rec['lab'], sk_rec['s13'], False)
        sk_cen, sk_corners = element_centroids_vec(skin, sk_labs, 4)
        sk_vol, sk_vol_src = instance_volume(frame, skin, sk_labs, h_mm, 1.0)
        sk_dropped = isolated_spikes(sk_corners, sk_vm_max, sk_vm_med)
        sk_kept = sk_vm_max[~sk_dropped]
        sk_p99, sk_p999 = np.percentile(sk_vm_max, [99.0, 99.9])
        sk_s13_p99 = float(np.percentile(sk_s13_max, 99.0))
        sk_worst = int(np.argmax(sk_vm_max))
        skin_report = {
            'element_count': int(len(sk_labs)),
            'min_vm': round(float(sk_vm_max.min()), 3),
            'mean_vm': round(float(sk_vm_max.mean()), 3),
            'p99_vm': round(float(sk_p99), 2),
            'p999_vm': round(float(sk_p999), 2),
            'max_vm': round(float(sk_vm_max.max()), 2),
            's13_p99': round(sk_s13_p99, 2),
            'SF_raw': round(sf(float(sk_vm_max.max())), 4),
            'SF_p999': round(sf(float(sk_p999)), 4),
            'SF_filtered': round(sf(float(sk_kept.max())), 4),
            'filtered_max_vm': round(float(sk_kept.max()), 2),
            'elements_dropped': int(np.count_nonzero(sk_dropped)),
            'worst_element_label': int(sk_labs[sk_worst]),
            'worst_centroid': [round(float(c), 2) for c in sk_cen[sk_worst]],
        }

        # Lattice statistics + zone breakdown (hot box B, mid-arm, base block)
        lat_vals = s_field.getSubset(region=lattice, position=INTEGRATION_POINT, readOnly=True).values
        la_rec = np.fromiter(
            ((v.elementLabel, v.mises, abs(float(field_data(v)[s13_idx]))) for v in lat_vals),
            dtype=[('lab', np.int64), ('vm', np.float64), ('s13', np.float64)],
            count=len(lat_vals),
        )
        la_labs, la_vm_max, _ = grouped_stress(la_rec['lab'], la_rec['vm'], False)
        _, la_s13_max, _ = grouped_stress(la_rec['lab'], la_rec['s13'], False)
        la_cen, _ = element_centroids_vec(lattice, la_labs, 8)
        la_vol, la_vol_src = instance_volume(frame, lattice, la_labs, h_mm, 1.0)
        la_p99, la_p999 = np.percentile(la_vm_max, [99.0, 99.9])
        la_s13_p99 = float(np.percentile(la_s13_max, 99.0))
        top_idx = np.argsort(la_vm_max)[-5:][::-1]
        top5 = [
            {
                'label': int(la_labs[i]),
                'vm': round(float(la_vm_max[i]), 2),
                'SF': round(sf(float(la_vm_max[i])), 4),
                'centroid': [round(float(c), 2) for c in la_cen[i]],
            }
            for i in top_idx
        ]

        # Zones matching grading regions
        cx, cz = la_cen[:, 0], la_cen[:, 2]
        m_hot = (cx >= 100.0) & (cx <= 121.0) & (cz >= 22.0) & (cz <= 75.0)
        m_base = (cx <= 60.0) & (cz <= 35.0)
        m_mid = ~(m_hot | m_base)
        zone_stats = {}
        for zname, zm in (('hot_boxB', m_hot), ('mid_arm', m_mid), ('base_block', m_base)):
            zv = la_vm_max[zm]
            zone_stats[zname] = {
                'voxels': int(np.count_nonzero(zm)),
                'mean_vm': round(float(zv.mean()), 2) if len(zv) else None,
                'p99_vm': round(float(np.percentile(zv, 99.0)), 2) if len(zv) else None,
                'p999_vm': round(float(np.percentile(zv, 99.9)), 2) if len(zv) else None,
                'max_vm': round(float(zv.max()), 2) if len(zv) else None,
                'SF_p999': round(sf(float(np.percentile(zv, 99.9))), 4) if len(zv) else None,
            }

        lat_report = {
            'element_count': int(len(la_labs)),
            'min_vm': round(float(la_vm_max.min()), 3),
            'mean_vm': round(float(la_vm_max.mean()), 2),
            'p99_vm': round(float(la_p99), 2),
            'p999_vm': round(float(la_p999), 2),
            'max_vm': round(float(la_vm_max.max()), 2),
            's13_p99': round(la_s13_p99, 2),
            'SF_raw': round(sf(float(la_vm_max.max())), 4),
            'SF_p999': round(sf(float(la_p999)), 4),
            'elements_SF_lt_1_5': int(np.count_nonzero(la_vm_max > YIELD_MPA / 1.5)),
            'elements_SF_lt_1_65': int(np.count_nonzero(la_vm_max > YIELD_MPA / 1.65)),
            'top5_voxels': top5,
            'zones': zone_stats,
        }

        skin_mass = mass_factor * sk_vol
        lat_mass = mass_factor * la_vol
        tot_mass = skin_mass + lat_mass
        stiffness = FULL_FORCE_N / mean_u
        dat_info = parse_dat_distortion(STEM + '.dat')

        out = dict(stats)
        out.update(
            skin=skin_report,
            lattice=lat_report,
            skin_volume_mm3=round(sk_vol, 2),
            lattice_volume_mm3=round(la_vol, 2),
            skin_volume_source=sk_vol_src,
            lattice_volume_source=la_vol_src,
            skin_mass_full_kg=round(skin_mass, 5),
            lattice_mass_full_kg=round(lat_mass, 5),
            mass_full_kg=round(tot_mass, 5),
            mean_ring_U_along_F_mm=round(mean_u, 5),
            stiffness_N_per_mm=round(stiffness, 2),
            specific_stiffness_N_per_mm_kg=round(stiffness / tot_mass, 1),
            max_U_mm=round(max_u, 5),
            equilibrium=eq_check,
            dat_quality=dat_info,
            whole_SF_raw=min(skin_report['SF_raw'], lat_report['SF_raw']),
            whole_SF_p999=min(skin_report['SF_p999'], lat_report['SF_p999']),
        )
        out_json = os.path.join(OUT_DIR, 'graded_diamond_results.json')
        json.dump(out, open(out_json, 'w'), indent=2)
        print('WROTE', out_json)
        print('Mass=%.4f kg (skin=%.4f, lat=%.4f) | k=%.1f N/mm | U_max=%.4f mm' % (
            tot_mass, skin_mass, lat_mass, stiffness, max_u))
        print('Skin: max=%.1f p99.9=%.1f SF_raw=%.3f SF_p99.9=%.3f SF_filt=%.3f |S13|_p99=%.1f' % (
            skin_report['max_vm'], skin_report['p999_vm'], skin_report['SF_raw'],
            skin_report['SF_p999'], skin_report['SF_filtered'], skin_report['s13_p99']))
        print('Lat : max=%.1f p99.9=%.1f SF_raw=%.3f SF_p99.9=%.3f (<1.5=%d) |S13|_p99=%.1f' % (
            lat_report['max_vm'], lat_report['p999_vm'], lat_report['SF_raw'],
            lat_report['SF_p999'], lat_report['elements_SF_lt_1_5'], lat_report['s13_p99']))
    finally:
        odb.close()


if __name__ == '__main__':
    main()
