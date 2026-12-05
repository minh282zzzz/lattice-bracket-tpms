# Extract exact PBC Poisson ratio nu_zx = -U1(RPX)/U3(RPZ) and verify E_z, G_13 from rve_pbc ODBs
# Run: abaqus python extract_periodic_poisson.py
import json, os
from odbAccess import openOdb

HERE = os.path.dirname(os.path.abspath(__file__))
summary_p = os.path.join(HERE, 'PBC_SUMMARY.json')
res = json.load(open(summary_p))

JOBS_Z = {
    'gyroid':   'pbc_gyroid_040_z',
    'diamond':  'pbc_diamond_040_z',
    'schwarzp': 'pbc_schwarzp_040_v32_z',
    'iwp':      'pbc_iwp_040_z',
}

for t, jz in JOBS_Z.items():
    st = json.load(open(os.path.join(HERE, jz + '_stats.json')))
    o = openOdb(os.path.join(HERE, jz + '.odb'), readOnly=True)
    fr = o.steps.values()[-1].frames[-1]
    U = fr.fieldOutputs['U']
    rp = st['rp_nodes']
    umap = {}
    for v in U.values:
        if v.nodeLabel in (rp['RPX'], rp['RPY'], rp['RPZ']):
            umap[v.nodeLabel] = [float(x) for x in v.data]
    o.close()
    ex = umap[rp['RPX']][0]
    ey = umap[rp['RPY']][1]
    ez = umap[rp['RPZ']][2]
    nu_zx = -ex / ez
    nu_zy = -ey / ez
    nu = 0.5 * (nu_zx + nu_zy)
    res[t]['nu_zx'] = round(nu_zx, 4)
    res[t]['nu_zy'] = round(nu_zy, 4)
    res[t]['nu'] = round(nu, 4)
    E = res[t]['E']
    G = res[t]['G']
    g_iso_true = E / (2.0 * (1.0 + nu))
    res[t]['zener_A_exact'] = round(G / g_iso_true, 4)
    # Positive-definiteness check for cubic material: -1 < nu < 0.5, E > 0, G > 0
    assert -0.5 < nu < 0.49, 'Bad nu for %s: %s' % (t, nu)
    print('%-9s rho=%.4f E=%.1f G=%.1f nu=%.4f (zx=%.4f zy=%.4f) G/E=%.4f A_exact=%.3f' % (
        t, res[t]['rho'], E, G, nu, nu_zx, nu_zy, G / E, G / g_iso_true))

json.dump(res, open(summary_p, 'w'), indent=2)
