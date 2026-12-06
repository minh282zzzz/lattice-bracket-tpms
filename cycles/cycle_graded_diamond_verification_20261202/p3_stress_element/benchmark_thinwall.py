# -*- coding: utf-8 -*-
"""P3 Track B: Ti-6Al-4V Thin-Wall Cantilever Bending Benchmark (C3D8 vs C3D8I vs C3D20R).
Tests through-thickness Nz = 1, 2, 3 across actual graded Diamond thicknesses
t in {0.534, 0.641, 0.961} mm with in-plane element step dx = dy = 0.45 mm (matching voxel h=0.45).
"""
from __future__ import print_function
import json
import math
import os
import subprocess
import numpy as np

OUT_DIR = r'D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond_verification_20261202\p3_stress_element\thinwall_bench'
ABAQUS_BAT = r'C:\SIMULIA\Commands\abaqus.bat'
E_MPA = 113763.0
NU = 0.35
G_MPA = E_MPA / (2.0 * (1.0 + NU))
L_SPAN = 4.5   # mm (10 elements at h = 0.45 mm)
B_WIDTH = 1.8  # mm (4 elements at h = 0.45 mm)
NX = 10
NY = 4
THICKNESSES = [0.534, 0.641, 0.961]
ETYPES = ['C3D8', 'C3D8I', 'C3D20R']
NZ_LIST = [1, 2, 3]


def timoshenko_ref(t_mm, p_tip_n):
    I_yy = B_WIDTH * (t_mm ** 3) / 12.0
    A = B_WIDTH * t_mm
    kappa = 5.0 / 6.0
    w_eb = p_tip_n * (L_SPAN ** 3) / (3.0 * E_MPA * I_yy)
    w_sh = p_tip_n * L_SPAN / (kappa * G_MPA * A)
    w_tot = w_eb + w_sh
    # Outer-fiber axial stress at midspan x = L_SPAN / 2 (far from root clamping & tip load)
    sig_mid_outer = (p_tip_n * (0.5 * L_SPAN)) * (0.5 * t_mm) / I_yy
    return {
        'w_eb_mm': w_eb,
        'w_shear_mm': w_sh,
        'w_timoshenko_mm': w_tot,
        'sigma_xx_midspan_outer_MPa': sig_mid_outer,
    }


def write_cantilever_inp(job_path, t_mm, etype, nz, p_tip_n):
    is_quad = (etype == 'C3D20R')
    mult = 2 if is_quad else 1
    nx2, ny2, nz2 = NX * mult, NY * mult, nz * mult
    dx = L_SPAN / nx2
    dy = B_WIDTH / ny2
    dz = t_mm / nz2

    nodes = {}
    nmap = np.full((nx2 + 1, ny2 + 1, nz2 + 1), -1, dtype=np.int64)
    nid = 0
    for ix in range(nx2 + 1):
        for iy in range(ny2 + 1):
            for iz in range(nz2 + 1):
                if is_quad and ((ix % 2) + (iy % 2) + (iz % 2) >= 2):
                    continue
                nid += 1
                nmap[ix, iy, iz] = nid
                nodes[nid] = (ix * dx, iy * dy, (iz - 0.5 * nz2) * dz)

    elems = []
    root_nodes = []
    tip_faces = []
    eid = 0
    for ex in range(NX):
        for ey in range(NY):
            for ez in range(nz):
                eid += 1
                x0, y0, z0 = ex * mult, ey * mult, ez * mult
                if not is_quad:
                    c = [
                        nmap[x0, y0, z0], nmap[x0 + 1, y0, z0], nmap[x0 + 1, y0 + 1, z0], nmap[x0, y0 + 1, z0],
                        nmap[x0, y0, z0 + 1], nmap[x0 + 1, y0, z0 + 1], nmap[x0 + 1, y0 + 1, z0 + 1], nmap[x0, y0 + 1, z0 + 1],
                    ]
                else:
                    c = [
                        nmap[x0, y0, z0], nmap[x0 + 2, y0, z0], nmap[x0 + 2, y0 + 2, z0], nmap[x0, y0 + 2, z0],
                        nmap[x0, y0, z0 + 2], nmap[x0 + 2, y0, z0 + 2], nmap[x0 + 2, y0 + 2, z0 + 2], nmap[x0, y0 + 2, z0 + 2],
                        nmap[x0 + 1, y0, z0], nmap[x0 + 2, y0 + 1, z0], nmap[x0 + 1, y0 + 2, z0], nmap[x0, y0 + 1, z0],
                        nmap[x0 + 1, y0, z0 + 2], nmap[x0 + 2, y0 + 1, z0 + 2], nmap[x0 + 1, y0 + 2, z0 + 2], nmap[x0, y0 + 1, z0 + 2],
                        nmap[x0, y0, z0 + 1], nmap[x0 + 2, y0, z0 + 1], nmap[x0 + 2, y0 + 2, z0 + 1], nmap[x0, y0 + 2, z0 + 1],
                    ]
                elems.append((eid, [int(v) for v in c]))
                if ex == NX - 1:
                    tip_faces.append((eid, 'S4'))  # Face S4 on hex is nodes 2-3-7-6 (x = xmax face!)

    root_nodes = [int(v) for v in nmap[0, :, :].ravel() if v > 0]
    tip_nodes = [int(v) for v in nmap[nx2, :, :].ravel() if v > 0]
    tau = p_tip_n / (B_WIDTH * t_mm)

    with open(job_path, 'w') as fp:
        fp.write('*Heading\nThinwall bench t=%.3fmm %s Nz=%d\n' % (t_mm, etype, nz))
        fp.write('*Node\n')
        for k in sorted(nodes.keys()):
            x, y, z = nodes[k]
            fp.write('%d, %.8f, %.8f, %.8f\n' % (k, x, y, z))
        fp.write('*Element, type=%s, elset=ALL_E\n' % etype)
        for e, c in elems:
            fp.write('%d, %s\n' % (e, ', '.join(str(v) for v in c)))
        fp.write('*Nset, nset=ROOT\n')
        for i in range(0, len(root_nodes), 16):
            fp.write(', '.join(str(v) for v in root_nodes[i:i + 16]) + '\n')
        fp.write('*Nset, nset=TIP_N\n')
        for i in range(0, len(tip_nodes), 16):
            fp.write(', '.join(str(v) for v in tip_nodes[i:i + 16]) + '\n')
        fp.write('*Surface, type=ELEMENT, name=TIP_SURF\n')
        for eid_s, f_s in tip_faces:
            fp.write('%d, %s\n' % (eid_s, f_s))
        fp.write('*Solid Section, elset=ALL_E, material=TI64\n,\n')
        fp.write('*Material, name=TI64\n*Elastic\n%.1f, %.2f\n' % (E_MPA, NU))
        fp.write('*Boundary\nROOT, ENCASTRE\n')
        fp.write('*Step, name=Bend, nlgeom=NO\n*Static\n')
        fp.write('*Dsload\nTIP_SURF, TRVEC, %.10e, 0.0, 0.0, 1.0\n' % tau)
        fp.write('*Output, field\n*Node Output\nU, RF\n*Element Output\nS, EVOL\n*End Step\n')


def main():
    if not os.path.exists(OUT_DIR):
        os.makedirs(OUT_DIR)
    os.chdir(OUT_DIR)
    cases = []
    for t_mm in THICKNESSES:
        # Pick tip load giving ~50 MPa bending stress (pure linear elastic)
        I_yy = B_WIDTH * (t_mm ** 3) / 12.0
        p_tip = 50.0 * I_yy / (L_SPAN * 0.5 * t_mm)
        ref = timoshenko_ref(t_mm, p_tip)
        for et in ETYPES:
            for nz in NZ_LIST:
                jname = 'tw_t%03d_%s_nz%d' % (int(round(t_mm * 1000)), et.lower(), nz)
                inp = os.path.join(OUT_DIR, jname + '.inp')
                write_cantilever_inp(inp, t_mm, et, nz, p_tip)
                cases.append({'job': jname, 't_mm': t_mm, 'etype': et, 'nz': nz, 'p_tip_N': p_tip, 'ref': ref})
    json.dump(cases, open(os.path.join(OUT_DIR, 'bench_manifest.json'), 'w'), indent=2)
    print('Wrote %d thin-wall benchmark decks to %s' % (len(cases), OUT_DIR))


if __name__ == '__main__':
    main()
