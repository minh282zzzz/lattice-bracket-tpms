# -*- coding: utf-8 -*-
"""Abaqus Python 2.7: abaqus python extract_results_L8.py [gyroid diamond iwp schwarzp]

Read-only ODB access; all generated files stay in cycles/cycle8_real_lattice.
Stress percentiles use one maximum-IP Mises value per element. Spike filtering
uses the maximum of neighbours' median-IP Mises values, excluding the element
itself; neighbours share at least one corner node. Filtering is simultaneous,
not recursive. SF is JSON null for zero stress (infinite safety factor).
"""
from __future__ import division, print_function

import json
import math
import os
import sys

import numpy as np


PROJECT_ROOT = os.environ.get(
    'LATTICE_PROJECT_ROOT',
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
)
ROOT = os.path.join(PROJECT_ROOT, 'cycles', 'cycle8_real_lattice')
TYPES = ('gyroid', 'diamond', 'iwp', 'schwarzp')
TAG = os.environ.get('C8_TAG', '')   # '_test' -> <type>_test folders
DENSITY_T_PER_MM3 = 4.43e-9
YIELD_MPA = 882.528
FULL_FORCE_N = 5656.85
FORCE_DIRECTION = np.array([2000.0, 0.0, -2000.0]) / math.sqrt(8000000.0)


def sf(stress):
    return YIELD_MPA / stress if stress > 0.0 else None


def grouped_stress(labels, mises, want_medians):
    """Reduce IP stresses in label order; skip sorting already grouped output."""
    assert len(labels) > 0, 'No integration-point stress values'
    assert np.isfinite(mises).all() and (mises >= 0.0).all(), 'Invalid Mises stress'
    if (labels[1:] < labels[:-1]).any():
        order = np.argsort(labels, kind='mergesort')
        labels, mises = labels[order], mises[order]
    starts = np.r_[0, np.flatnonzero(labels[1:] != labels[:-1]) + 1]
    maxima = np.maximum.reduceat(mises, starts)
    medians = None
    if want_medians:
        counts = np.diff(np.r_[starts, len(labels)])
        if (counts == counts[0]).all():
            medians = np.median(mises.reshape(len(starts), int(counts[0])), axis=1)
        else:
            ordered = mises[np.lexsort((mises, labels))]
            medians = (ordered[starts + (counts - 1) // 2]
                       + ordered[starts + counts // 2]) * 0.5
    return labels[starts], maxima, medians


def isolated_spikes(corners, maxima, medians):
    """Compact node->element map, sorted by node then element median stress."""
    nodes = corners.ravel()
    incident_medians = np.repeat(medians, corners.shape[1])
    order = np.lexsort((incident_medians, nodes))
    nodes, incident_medians = nodes[order], incident_medians[order]
    starts = np.r_[0, np.flatnonzero(nodes[1:] != nodes[:-1]) + 1]
    ends = np.r_[starts[1:], len(nodes)]
    counts = ends - starts
    # All incidences see the largest median, except its own incidence sees
    # the second largest. A singleton node contributes no neighbour.
    neighbour_max = np.repeat(incident_medians[ends - 1], counts)
    neighbour_max[ends - 1] = incident_medians[np.maximum(ends - 2, starts)]
    neighbour_max[starts[counts == 1]] = -np.inf
    original_order = np.empty_like(neighbour_max)
    original_order[order] = neighbour_max
    baseline = original_order.reshape(corners.shape).max(axis=1)
    return np.isfinite(baseline) & (maxima > 1.5 * baseline)


def self_check():
    labels, maxima, medians = grouped_stress(
        np.array([9, 2, 9, 2, 9]), np.array([8., 4., 2., 6., 5.]), True)
    assert labels.tolist() == [2, 9], 'Stress grouping self-check failed'
    assert maxima.tolist() == [6., 8.] and medians.tolist() == [5., 5.], \
        'IP maximum/median self-check failed'
    corners = np.array([[1, 2, 3, 4], [1, 5, 6, 7], [8, 9, 10, 11]])
    spikes = isolated_spikes(corners, np.array([100., 10., 999.]),
                             np.array([10., 10., 999.]))
    assert spikes.tolist() == [True, False, False], 'Neighbour filter self-check failed'
    assert abs(2.0 * DENSITY_T_PER_MM3 * 1000.0 * 10000.0 - 0.0886) < 1e-12, \
        'Half-model mass/unit conversion self-check failed'


def field_data(value):
    from abaqusConstants import DOUBLE_PRECISION
    return value.dataDouble if value.precision == DOUBLE_PRECISION else value.data


def element_centroid(instance, label, corner_count):
    element = instance.getElementFromLabel(int(label))
    xyz = np.array([instance.getNodeFromLabel(int(n)).coordinates
                    for n in element.connectivity[:corner_count]], dtype=float)
    return xyz.mean(axis=0).tolist()


def skin_corners(instance):
    elements = instance.elements
    assert len(elements) > 0, 'SKIN-1 has no elements'
    assert all(str(e.type) == 'C3D10' for e in elements), 'SKIN-1 must contain C3D10 tets'
    labels = np.fromiter((e.label for e in elements), dtype=np.int64, count=len(elements))
    corners = np.array([e.connectivity[:4] for e in elements], dtype=np.int64)
    order = np.argsort(labels)
    return labels[order], corners[order]


def tet_volume(instance, corners):
    nodes = instance.nodes
    labels = np.fromiter((n.label for n in nodes), dtype=np.int64, count=len(nodes))
    xyz = np.array([n.coordinates for n in nodes], dtype=float)
    order = np.argsort(labels)
    labels, xyz = labels[order], xyz[order]
    indices = np.searchsorted(labels, corners)
    assert (indices < len(labels)).all(), 'Skin connectivity refers to missing nodes'
    assert (labels[indices] == corners).all(), 'Skin connectivity refers to missing nodes'
    p = xyz[indices]
    volumes = np.abs(np.einsum('ij,ij->i', p[:, 1] - p[:, 0],
                              np.cross(p[:, 2] - p[:, 0], p[:, 3] - p[:, 0]))) / 6.0
    assert np.isfinite(volumes).all() and (volumes > 0.0).all(), 'Degenerate/invalid skin tets'
    return float(volumes.sum())


def instance_volume(frame, instance, mesh_labels, corners, h_mm):
    if 'EVOL' in frame.fieldOutputs:
        values = frame.fieldOutputs['EVOL'].getSubset(region=instance).values
        if len(values):
            records = np.fromiter(((v.elementLabel, float(field_data(v))) for v in values),
                                  dtype=[('label', np.int64), ('volume', np.float64)],
                                  count=len(values))
            order = np.argsort(records['label'])
            assert np.array_equal(records['label'][order], mesh_labels), \
                'EVOL must have exactly one volume per element in %s' % str(instance.name)
            volumes = records['volume']
            assert np.isfinite(volumes).all() and (volumes > 0.0).all(), \
                'Invalid EVOL in %s' % str(instance.name)
            return float(volumes.sum()), 'EVOL'
    if corners is not None:
        return tet_volume(instance, corners), 'C3D10 corner determinant / 6'
    return float(len(mesh_labels)) * h_mm ** 3, 'C3D8 count * h_mm**3'


def stress_report(frame, instance, mesh_labels, corner_count, corners=None):
    from abaqusConstants import INTEGRATION_POINT, MISES
    field = frame.fieldOutputs['S']
    assert MISES in field.validInvariants, 'S does not supply the Mises invariant'
    values = field.getSubset(region=instance, position=INTEGRATION_POINT, readOnly=True).values
    records = np.fromiter(((v.elementLabel, v.mises) for v in values),
                          dtype=[('label', np.int64), ('vm', np.float64)], count=len(values))
    labels, maxima, medians = grouped_stress(records['label'], records['vm'], corners is not None)
    assert np.array_equal(labels, mesh_labels), \
        'Missing/extra element stresses in %s' % str(instance.name)
    p99, p999 = np.percentile(maxima, [99.0, 99.9])
    worst = np.argsort(maxima)[-10:][::-1]
    top = [dict(label=int(labels[i]), vm=float(maxima[i]),
                centroid=element_centroid(instance, labels[i], corner_count)) for i in worst]
    report = dict(element_count=int(len(labels)), max_vm=float(maxima.max()), min_vm=float(maxima.min()), mean_vm=float(maxima.mean()),
                  p99_vm=float(p99), p999_vm=float(p999), SF_raw=sf(float(maxima.max())),
                  SF_p999=sf(float(p999)), worst_element_label=top[0]['label'],
                  centroid=top[0]['centroid'], worst_10_elements=top)
    if corners is not None:
        dropped = isolated_spikes(corners, maxima, medians)
        kept = maxima[~dropped]
        assert len(kept) > 0, 'Spike filter removed every skin element'
        report['SF_filtered'] = sf(float(kept.max()))
        report['filtered_max_vm'] = float(kept.max())
        report['elements_dropped'] = int(np.count_nonzero(dropped))
    else:
        report['elements_SF_lt_1_5'] = int(np.count_nonzero(maxima > YIELD_MPA / 1.5))
        report['elements_SF_lt_1_65'] = int(np.count_nonzero(maxima > YIELD_MPA / 1.65))
    return report


def process(kind):
    from odbAccess import openOdb
    folder = os.path.join(ROOT, str(kind) + TAG)
    stem = os.path.join(folder, 'c8_' + str(kind))
    for path in (stem + '.odb', stem + '_stats.json'):
        assert os.path.isfile(path), 'Missing required file: %s' % path
    with open(stem + '_stats.json', 'r') as stream:
        stats = json.load(stream)
    stats = dict((str(k), v) for k, v in stats.items())
    assert str(stats.get('type')) == kind, 'stats.json type does not match %s' % kind
    h_mm = float(stats['h_mm'])
    assert np.isfinite(h_mm) and h_mm > 0.0, 'stats h_mm must be positive and finite'
    odb = openOdb(path=str(stem + '.odb'), readOnly=True)
    try:
        assert 'Load' in odb.steps, 'Missing Load step: %s' % stem
        step = odb.steps['Load']
        assert len(step.frames) > 0, 'Load step has no frames: %s' % stem
        frame = step.frames[-1]
        assert frame.incrementNumber > 0 and abs(frame.frameValue - step.timePeriod) <= \
            1e-6 * max(1.0, abs(step.timePeriod)), 'Load step is incomplete: %s' % stem
        for key in ('U', 'S'):
            assert key in frame.fieldOutputs, 'Missing field %s: %s' % (key, stem)
        instances = odb.rootAssembly.instances
        for name in ('SKIN-1', 'LATTICE-1'):
            assert name in instances, 'Missing instance %s: %s' % (name, stem)
        skin, lattice = instances['SKIN-1'], instances['LATTICE-1']
        assert 'RING_NODES' in skin.nodeSets, 'Missing SKIN-1 node set RING_NODES'
        ring = skin.nodeSets['RING_NODES']
        ring_values = frame.fieldOutputs['U'].getSubset(region=ring).values
        assert len(ring_values) == len(ring.nodes) and len(ring_values) > 0, \
            'Missing/empty displacement output on RING_NODES'
        mean_u = math.fsum(float(np.dot(field_data(v), FORCE_DIRECTION))
                           for v in ring_values) / len(ring_values)
        assert np.isfinite(mean_u) and mean_u > 0.0, 'Mean ring U along F must be positive'
        max_u = 0.0
        for instance in (skin, lattice):
            values = frame.fieldOutputs['U'].getSubset(region=instance).values
            assert len(values) == len(instance.nodes), 'Incomplete nodal U in %s' % str(instance.name)
            magnitudes = np.fromiter((v.magnitude for v in values), dtype=float, count=len(values))
            assert len(magnitudes) > 0 and np.isfinite(magnitudes).all(), 'Missing/invalid nodal U'
            max_u = max(max_u, float(magnitudes.max()))
        skin_labels, corners = skin_corners(skin)
        assert all(str(e.type) == 'C3D8' for e in lattice.elements), 'LATTICE-1 must contain C3D8 voxels'
        lat_labels = np.sort(np.fromiter((e.label for e in lattice.elements),
                             dtype=np.int64, count=len(lattice.elements)))
        assert len(lat_labels) > 0, 'LATTICE-1 has no elements'
        skin_vol, skin_source = instance_volume(frame, skin, skin_labels, corners, h_mm)
        lat_vol, lat_source = instance_volume(frame, lattice, lat_labels, None, h_mm)
        skin_report = stress_report(frame, skin, skin_labels, 4, corners)
        lat_report = stress_report(frame, lattice, lat_labels, 8)
        mass_factor = (2.0 if stats.get('half_model', True) else 1.0) * DENSITY_T_PER_MM3 * 1000.0  # mirror half; t -> kg
        result = dict(stats)
        result.update(skin=skin_report, lattice=lat_report,
                      skin_volume_half_mm3=skin_vol, lattice_volume_half_mm3=lat_vol,
                      skin_volume_source=skin_source, lattice_volume_source=lat_source,
                      skin_mass_full_kg=mass_factor * skin_vol,
                      lattice_mass_full_kg=mass_factor * lat_vol,
                      mass_full_kg=mass_factor * (skin_vol + lat_vol),
                      mean_ring_U_along_F_mm=mean_u, stiffness_N_per_mm=FULL_FORCE_N / mean_u,
                      max_U_mm=max_u, force_full_N=FULL_FORCE_N, yield_MPa=YIELD_MPA,
                      density_t_per_mm3=DENSITY_T_PER_MM3, step='Load',
                      frame_value=float(frame.frameValue), step_complete=True)
    finally:
        odb.close()
    with open(stem + '_results.json', 'w') as stream:
        json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')
    print('%s: mass %.6f kg; stiffness %.2f N/mm; max U %.6f mm; '
          'skin SF raw/filtered/p99.9 %s/%s/%s; lattice SF raw/p99.9 %s/%s; '
          'lattice SF<1.5: %d; skin spikes dropped: %d' %
          (kind, result['mass_full_kg'], result['stiffness_N_per_mm'], max_u,
           fmt(skin_report['SF_raw']), fmt(skin_report['SF_filtered']), fmt(skin_report['SF_p999']),
           fmt(lat_report['SF_raw']), fmt(lat_report['SF_p999']),
           lat_report['elements_SF_lt_1_5'], skin_report['elements_dropped']))
    return result


def fmt(value):
    return 'inf' if value is None else '%.3f' % value


def write_comparison():
    lines = ['# Cycle 8 comparison', '',
             'C8 is real-geometry lattice, uniform rho 0.25, cell 8 mm, all-hole supports, '
             + ('%s. Mass and stiffness refer to the full bracket. '
                % ('full test model, coarse mesh' if TAG else 'half model mirrored'))
             + 'Stresses are MPa; coordinates and displacements are mm.', '',
             '| type | mass kg | stiffness N/mm | max U mm | skin SF raw / filtered / p99.9 | '
             'lattice SF raw / p99.9 | lattice elems SF<1.5 | wall mm | rho voxel |',
             '|---|---:|---:|---:|---|---|---:|---:|---:|']
    # Include earlier finished types when processing only a subset this time.
    for kind in TYPES:
        stem = os.path.join(ROOT, kind + TAG, 'c8_' + kind)
        if not (os.path.isfile(stem + '.odb') and os.path.isfile(stem + '_results.json')):
            continue
        with open(stem + '_results.json', 'r') as stream:
            r = json.load(stream)
        if not r.get('step_complete', False):
            continue
        s, lat = r['skin'], r['lattice']
        lines.append('| %s | %.6f | %.2f | %.6f | %s / %s / %s | %s / %s | %d | %.3f | %.4f |' %
                     (kind, r['mass_full_kg'], r['stiffness_N_per_mm'], r['max_U_mm'],
                      fmt(s['SF_raw']), fmt(s['SF_filtered']), fmt(s['SF_p999']),
                      fmt(lat['SF_raw']), fmt(lat['SF_p999']), lat['elements_SF_lt_1_5'],
                      r['wall_mm'], r['rho_voxel']))
    lines.extend([
        '| C1 homogenised gyroid ladder (short-hole BC) | 0.2797 | 6280 | - | - | 1.317 / - (core) | - | - | - |',
        '| C6b best homogenised design | 0.2864 | 7946 | - | - / 2.101 / 2.499 | 1.670 / - (core) | - | - | - |',
        '', 'Reference core SF values describe homogenised cores. C8 percentiles use per-element '
        'maximum integration-point Mises; skin filtering excludes isolated peaks above 1.5 times '
        'the largest neighbouring element median-IP Mises (shared corner nodes, self excluded). '
        'SF null in JSON means infinite SF at zero stress.', '',
        'Rows may include results saved by an earlier invocation; rerun each type after replacing its ODB.', ''])
    path = os.path.join(ROOT, 'CYCLE8%s_COMPARE.md' % TAG.upper())
    with open(path, 'w') as stream:
        stream.write('\n'.join(lines))
    print('Wrote ' + path)


def main():
    self_check()
    assert os.path.isdir(ROOT), 'Missing cycle 8 directory: %s' % ROOT
    requested = [str(t).lower() for t in sys.argv[1:]]
    assert all(t in TYPES for t in requested), 'Types must be: %s' % ', '.join(TYPES)
    if not requested:
        requested = [t for t in TYPES if os.path.isfile(os.path.join(ROOT, t + TAG, 'c8_' + t + '.odb'))]
    assert requested, 'No c8_<type>.odb files found under %s' % ROOT
    for kind in TYPES:
        if kind in requested:
            process(kind)
    write_comparison()


if __name__ == '__main__':
    main()
