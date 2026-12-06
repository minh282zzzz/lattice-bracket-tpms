# -*- coding: utf-8 -*-
"""P0 Independent ODB Audit for graded_diamond_L10_h045 (Abaqus Python 2.7, readOnly=True).
Run: C:\SIMULIA\Commands\abaqus.bat python audit_odb_independent.py
"""
from __future__ import division, print_function
import datetime
import hashlib
import json
import math
import os
import re
import numpy as np
from odbAccess import openOdb
from abaqusConstants import INTEGRATION_POINT, DOUBLE_PRECISION

SRC_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond'
OUT_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond_verification_20261202\p0_odb_audit'
STEM = os.path.join(SRC_DIR, 'graded_diamond_L10_h045')
DENSITY = 4.43e-9
YIELD_MPA = 882.528
ALLOW_15 = YIELD_MPA / 1.5   # 588.352 MPa
ALLOW_165 = YIELD_MPA / 1.65

if not os.path.exists(OUT_DIR):
    os.makedirs(OUT_DIR)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fp:
        while True:
            buf = fp.read(1048576)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


def field_data(val):
    return val.dataDouble if val.precision == DOUBLE_PRECISION else val.data


def parse_inp_loads_and_skin(inp_path):
    """Parse SKIN C3D10 undeformed node/conn & exact *Cload vectors from .inp."""
    part = None
    sec = None
    skin_nodes = {}
    skin_elems = []
    cloads = []
    with open(inp_path, 'r') as fp:
        for raw in fp:
            s = raw.strip()
            if not s or s.startswith('**'):
                continue
            if s.startswith('*'):
                up = s.upper()
                if up.startswith('*PART'):
                    part = s.split('=')[1].strip().upper()
                    sec = None
                elif up.startswith('*END PART'):
                    part = None
                    sec = None
                elif part == 'SKIN' and up.startswith('*NODE') and not up.startswith('*NODE OUTPUT'):
                    sec = 'SKIN_NODE'
                elif part == 'SKIN' and up.startswith('*ELEMENT') and not up.startswith('*ELEMENT OUTPUT'):
                    sec = 'SKIN_ELEM'
                elif up.startswith('*CLOAD'):
                    sec = 'CLOAD'
                else:
                    sec = None
                continue
            p = s.split(',')
            if sec == 'SKIN_NODE':
                skin_nodes[int(p[0])] = [float(p[1]), float(p[2]), float(p[3])]
            elif sec == 'SKIN_ELEM':
                skin_elems.append([int(v) for v in p[1:]])
            elif sec == 'CLOAD':
                # format: SKIN-1.RING_NODES, dof, val  OR  node, dof, val
                cloads.append((p[0].strip(), int(p[1]), float(p[2])))
    return skin_nodes, np.array(skin_elems, dtype=np.int64), cloads


def c3d10_undeformed_4gp_volume(skin_nodes, skin_elems):
    """Exact 4-point Gauss quadrature volume for curved 10-node tetrahedra + 4-corner linear tet volume."""
    max_nid = max(skin_nodes.keys())
    xyz_arr = np.zeros((max_nid + 1, 3), dtype=np.float64)
    for nid, c in skin_nodes.items():
        xyz_arr[nid] = c
    coords = xyz_arr[skin_elems]  # (E, 10, 3)

    # Corner straight-tet volume
    v0, v1, v2, v3 = coords[:, 0], coords[:, 1], coords[:, 2], coords[:, 3]
    lin_vol = np.abs(np.einsum('ij,ij->i', v1 - v0, np.cross(v2 - v0, v3 - v0))) / 6.0

    # Curved quadratic C3D10 volume via 4-point Gauss rule (L0 = 1 - L1 - L2 - L3)
    # Abaqus C3D10 nodes: corners 0,1,2,3; mid-edges (0,1)=4, (1,2)=5, (0,2)=6, (0,3)=7, (1,3)=8, (2,3)=9
    a = (5.0 - math.sqrt(5.0)) / 20.0
    b = (5.0 + 3.0 * math.sqrt(5.0)) / 20.0
    gps = [(b, a, a, a), (a, b, a, a), (a, a, b, a), (a, a, a, b)]
    dl = np.array([[-1.0, -1.0, -1.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
    pairs = ((0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3))
    quad_vol = np.zeros(len(skin_elems), dtype=np.float64)
    neg_gp_count = 0
    for L in gps:
        dN_corners = np.array([(4.0 * L[k] - 1.0) * dl[k] for k in range(4)])
        dN_mids = np.array([4.0 * (L[i] * dl[j] + L[j] * dl[i]) for i, j in pairs])
        dN = np.vstack([dN_corners, dN_mids])  # (10, 3)
        J = np.einsum('nai,aj->nij', coords, dN)
        detJ = np.linalg.det(J)
        neg_gp_count += int(np.count_nonzero(detJ <= 0.0))
        quad_vol += np.abs(detJ) / 24.0
    return float(lin_vol.sum()), float(quad_vol.sum()), neg_gp_count


def main():
    prov_files = [
        'graded_diamond_L10_h045.inp', 'graded_diamond_L10_h045.odb',
        'graded_diamond_L10_h045.dat', 'graded_diamond_L10_h045.msg',
        'graded_diamond_L10_h045.sta', 'graded_diamond_stats.json',
        'graded_diamond_results.json', os.path.join('skin_mesh_clean', 'skin_mesh.inp'),
    ]
    provenance = {}
    for rel in prov_files:
        fp = os.path.join(SRC_DIR, rel)
        st = os.stat(fp)
        provenance[rel.replace('\\', '/')] = {
            'bytes': int(st.st_size),
            'mtime': datetime.datetime.fromtimestamp(st.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
            'sha256': sha256_file(fp),
        }
    json.dump(provenance, open(os.path.join(OUT_DIR, 'input_provenance.json'), 'w'), indent=2)

    skin_nodes, skin_elems, cloads = parse_inp_loads_and_skin(STEM + '.inp')
    lin_vol_mm3, quad_vol_mm3, neg_gp = c3d10_undeformed_4gp_volume(skin_nodes, skin_elems)

    odb = openOdb(path=str(STEM + '.odb'), readOnly=True)
    try:
        step = odb.steps['Load']
        fr0 = step.frames[0]
        fr1 = step.frames[-1]
        assert len(step.frames) == 2 and abs(float(fr1.frameValue) - 1.0) < 1e-12
        skin = odb.rootAssembly.instances['SKIN-1']
        lat = odb.rootAssembly.instances['LATTICE-1']
        assert len(skin.elements) == 204778 and len(lat.elements) == 151357

        # Node coordinate dicts from ODB
        sk_xyz = dict((n.label, np.array(n.coordinates, dtype=np.float64)) for n in skin.nodes)
        la_xyz = dict((n.label, np.array(n.coordinates, dtype=np.float64)) for n in lat.nodes)

        # Element corner maps for IP coordinate estimation & centroid
        sk_conn = dict((e.label, e.connectivity[:4]) for e in skin.elements)
        la_conn = dict((e.label, e.connectivity[:8]) for e in lat.elements)

        # Check IP stress integrity on both instances
        s_field = fr1.fieldOutputs['S']
        inst_audit = {}
        for name, inst, expected_elems, expected_ip_per_el, xyz_map, conn_map in (
            ('SKIN-1', skin, 204778, 4, sk_xyz, sk_conn),
            ('LATTICE-1', lat, 151357, 8, la_xyz, la_conn),
        ):
            sub = s_field.getSubset(region=inst, position=INTEGRATION_POINT, readOnly=True).values
            el_arr = np.empty(len(sub), dtype=np.int64)
            ip_arr = np.empty(len(sub), dtype=np.int32)
            vm_arr = np.empty(len(sub), dtype=np.float64)
            non_finite = 0
            for idx, v in enumerate(sub):
                el_arr[idx] = v.elementLabel
                ip_arr[idx] = getattr(v, 'integrationPoint', -1)
                vm = float(v.mises)
                if math.isnan(vm) or math.isinf(vm):
                    non_finite += 1
                vm_arr[idx] = vm

            # Verify no missing or duplicate (el, ip)
            order = np.lexsort((ip_arr, el_arr))
            el_s, ip_s, vm_s = el_arr[order], ip_arr[order], vm_arr[order]
            dup_pairs = int(np.count_nonzero((el_s[1:] == el_s[:-1]) & (ip_s[1:] == ip_s[:-1])))
            starts = np.r_[0, np.flatnonzero(el_s[1:] != el_s[:-1]) + 1]
            counts = np.diff(np.r_[starts, len(el_s)])
            unique_elems = int(len(starts))
            bad_ip_counts = int(np.count_nonzero(counts != expected_ip_per_el))

            # Per-element max Mises
            el_labs = el_s[starts]
            el_max_vm = np.maximum.reduceat(vm_s, starts)
            p99, p999 = [float(x) for x in np.percentile(el_max_vm, [99.0, 99.9])]
            max_idx = int(np.argmax(vm_s))
            max_el = int(el_s[max_idx])
            max_ip = int(ip_s[max_idx])
            max_vm = float(vm_s[max_idx])
            # Approximate IP coord in undeformed config using shape centroid / voxel corner
            c_pts = np.array([xyz_map[nid] for nid in conn_map[max_el]])
            el_centroid = [round(float(x), 4) for x in c_pts.mean(axis=0)]

            # Exact Gauss IP coordinate for C3D8 & C3D10
            if name == 'LATTICE-1':
                # Abaqus C3D8 8-GP ordering in natural coords (xi, eta, zeta in +/- 1/sqrt(3))
                g = 1.0 / math.sqrt(3.0)
                c3d8_ip_nat = [
                    (-g, -g, -g), (g, -g, -g), (-g, g, -g), (g, g, -g),
                    (-g, -g, g),  (g, -g, g),  (-g, g, g),  (g, g, g),
                ]
                xi, eta, zeta = c3d8_ip_nat[max_ip - 1]
                # Abaqus C3D8 nodes 0..7
                nat_nodes = [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
                N = np.array([0.125 * (1 + s1*xi) * (1 + s2*eta) * (1 + s3*zeta) for s1, s2, s3 in nat_nodes])
                ip_xyz = [round(float(x), 4) for x in N.dot(c_pts)]
            else:
                a = (5.0 - math.sqrt(5.0)) / 20.0
                b = (5.0 + 3.0 * math.sqrt(5.0)) / 20.0
                c3d10_ip_bary = [(b,a,a,a),(a,b,a,a),(a,a,b,a),(a,a,a,b)]
                L0, L1, L2, L3 = c3d10_ip_bary[max_ip - 1]
                ip_xyz = [round(float(x), 4) for x in (L0*c_pts[0] + L1*c_pts[1] + L2*c_pts[2] + L3*c_pts[3])]

            lt_15 = int(np.count_nonzero(el_max_vm > ALLOW_15))
            lt_165 = int(np.count_nonzero(el_max_vm > ALLOW_165))
            inst_audit[name] = {
                'expected_elements': expected_elems,
                'observed_elements': unique_elems,
                'total_ip_records': int(len(sub)),
                'expected_ip_per_elem': expected_ip_per_el,
                'elems_with_wrong_ip_count': bad_ip_counts,
                'duplicate_el_ip_pairs': dup_pairs,
                'non_finite_vm_count': non_finite,
                'max_vm_MPa': round(max_vm, 4),
                'max_elem_label': max_el,
                'max_ip_number': max_ip,
                'max_elem_centroid_mm': el_centroid,
                'max_ip_approx_xyz_mm': ip_xyz,
                'p99_elmax_MPa': round(p99, 4),
                'p999_elmax_MPa': round(p999, 4),
                'SF_raw': round(YIELD_MPA / max_vm, 5),
                'SF_p999': round(YIELD_MPA / p999, 5),
                'elems_below_SF_1_5': lt_15,
                'elems_below_SF_1_65': lt_165,
            }

        # Displacements: ring mean along F vs global max U
        ring_set = skin.nodeSets['RING_NODES']
        ring_vals = fr1.fieldOutputs['U'].getSubset(region=ring_set).values
        F_vec = np.array([4000.0, 0.0, -4000.0], dtype=np.float64)
        F_norm = float(np.linalg.norm(F_vec))
        F_dir = F_vec / F_norm
        ring_u_arr = np.array([field_data(v) for v in ring_vals], dtype=np.float64)
        ring_u_mean_vec = ring_u_arr.mean(axis=0)
        mean_ring_u_along_f = float(np.dot(ring_u_mean_vec, F_dir))
        k_stiff = F_norm / mean_ring_u_along_f

        max_u = 0.0
        max_u_info = {}
        for nm, inst, xyz_map in (('SKIN-1', skin, sk_xyz), ('LATTICE-1', lat, la_xyz)):
            u_vals = fr1.fieldOutputs['U'].getSubset(region=inst).values
            for v in u_vals:
                m = float(v.magnitude)
                if m > max_u:
                    max_u = m
                    max_u_info = {
                        'instance': nm,
                        'nodeLabel': int(v.nodeLabel),
                        'xyz_mm': [round(float(c), 4) for c in xyz_map[v.nodeLabel]],
                        'U_vec_mm': [round(float(c), 6) for c in field_data(v)],
                        'U_mag_mm': round(m, 6),
                    }

        # Applied Force & Moment from .inp + Reaction Force & Moment from ODB about origin (0,0,0)
        ring_node_labels = [n.label for n in ring_set.nodes]
        ring_coords = np.array([sk_xyz[lbl] for lbl in ring_node_labels], dtype=np.float64)
        # Reconstruct nodal load vector from cloads parsed in .inp
        f_per_node = np.zeros(3, dtype=np.float64)
        for target_str, dof, val in cloads:
            if 'RING_NODES' in target_str.upper():
                f_per_node[dof - 1] += val
        F_applied_total = f_per_node * len(ring_node_labels)
        M_applied_origin = np.cross(ring_coords, f_per_node[None, :]).sum(axis=0)

        # Reaction forces on BOLT_NODES AND check whole assembly non-zero RF just in case
        bolt_set = skin.nodeSets['BOLT_NODES']
        rf_vals = fr1.fieldOutputs['RF'].getSubset(region=bolt_set).values
        rf_coords = np.array([sk_xyz[v.nodeLabel] for v in rf_vals], dtype=np.float64)
        rf_vecs = np.array([field_data(v) for v in rf_vals], dtype=np.float64)
        RF_total = rf_vecs.sum(axis=0)
        M_reaction_origin = np.cross(rf_coords, rf_vecs).sum(axis=0)

        # Residual equilibrium (exact unrounded!)
        F_residual = F_applied_total + RF_total
        M_residual = M_applied_origin + M_reaction_origin
        F_rel_err = float(np.linalg.norm(F_residual) / np.linalg.norm(F_applied_total))
        M_rel_err = float(np.linalg.norm(M_residual) / np.linalg.norm(M_applied_origin))

        # Check all non-zero RF nodes outside BOLT_NODES
        non_bolt_rf_max = 0.0
        bolt_label_set = set(n.label for n in bolt_set.nodes)
        for nm, inst in (('SKIN-1', skin), ('LATTICE-1', lat)):
            for v in fr1.fieldOutputs['RF'].getSubset(region=inst).values:
                if nm == 'SKIN-1' and v.nodeLabel in bolt_label_set:
                    continue
                mag = float(np.linalg.norm(field_data(v)))
                if mag > non_bolt_rf_max:
                    non_bolt_rf_max = mag

        # Volume & mass reconciliation (Increment 0 undeformed EVOL vs Increment 1 EVOL vs C3D10 Gauss integral)
        evol_0_skin = float(sum(float(field_data(v)) for v in fr0.fieldOutputs['EVOL'].getSubset(region=skin).values))
        evol_1_skin = float(sum(float(field_data(v)) for v in fr1.fieldOutputs['EVOL'].getSubset(region=skin).values))
        evol_0_lat = float(sum(float(field_data(v)) for v in fr0.fieldOutputs['EVOL'].getSubset(region=lat).values))
        evol_1_lat = float(sum(float(field_data(v)) for v in fr1.fieldOutputs['EVOL'].getSubset(region=lat).values))
        count_h3_lat = float(len(lat.elements)) * (0.45 ** 3)

        audit = {
            'odb_meta': {
                'step': 'Load',
                'frame_count': len(step.frames),
                'final_increment': int(fr1.incrementNumber),
                'final_step_time': float(fr1.frameValue),
            },
            'stress_and_sf': inst_audit,
            'kinematics': {
                'ring_node_count': len(ring_node_labels),
                'ring_mean_U_vec_mm': [round(float(x), 6) for x in ring_u_mean_vec],
                'mean_ring_U_along_F_mm': round(mean_ring_u_along_f, 6),
                'applied_F_mag_N': round(F_norm, 6),
                'stiffness_k_N_per_mm': round(k_stiff, 4),
                'global_max_U': max_u_info,
            },
            'statics_equilibrium_origin_0_0_0': {
                'F_applied_N': [float(x) for x in F_applied_total],
                'RF_bolt_sum_N': [float(x) for x in RF_total],
                'F_residual_unrounded_N': [float(x) for x in F_residual],
                'F_rel_error_exact': F_rel_err,
                'M_applied_Nmm': [float(x) for x in M_applied_origin],
                'M_reaction_Nmm': [float(x) for x in M_reaction_origin],
                'M_residual_unrounded_Nmm': [float(x) for x in M_residual],
                'M_rel_error_exact': M_rel_err,
                'max_RF_outside_bolt_nodes_N': non_bolt_rf_max,
            },
            'volume_and_mass_audit': {
                'skin_linear_corner_vol_mm3': round(lin_vol_mm3, 4),
                'skin_curved_c3d10_4gp_vol_mm3': round(quad_vol_mm3, 4),
                'skin_curved_4gp_neg_detJ_count': neg_gp,
                'skin_odb_evol_inc0_mm3': round(evol_0_skin, 4),
                'skin_odb_evol_inc1_mm3': round(evol_1_skin, 4),
                'lattice_count_times_h3_mm3': round(count_h3_lat, 4),
                'lattice_odb_evol_inc0_mm3': round(evol_0_lat, 4),
                'lattice_odb_evol_inc1_mm3': round(evol_1_lat, 4),
                'est_pre_solve_linear_mass_kg': round((lin_vol_mm3 + count_h3_lat) * DENSITY * 1000.0, 6),
                'verified_undeformed_curved_mass_kg': round((quad_vol_mm3 + count_h3_lat) * DENSITY * 1000.0, 6),
                'odb_evol_inc0_mass_kg': round((evol_0_skin + evol_0_lat) * DENSITY * 1000.0, 6),
                'odb_evol_inc1_mass_kg': round((evol_1_skin + evol_1_lat) * DENSITY * 1000.0, 6),
                'delta_linear_vs_curved_skin_mm3': round(quad_vol_mm3 - lin_vol_mm3, 4),
                'delta_linear_vs_curved_mass_g': round((quad_vol_mm3 - lin_vol_mm3) * DENSITY * 1e6, 4),
            },
        }
        out_json = os.path.join(OUT_DIR, 'p0_independent_audit.json')
        json.dump(audit, open(out_json, 'w'), indent=2)
        print('WROTE', out_json)
        print(json.dumps(audit, indent=2))
    finally:
        odb.close()


if __name__ == '__main__':
    main()
