# Summarize all 4 TPMS Periodic-BC RVE results in rve_pbc/ -> PBC_SUMMARY.json & PBC_REPORT.md
import glob, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))

def read_rp_rf(dat_path, rpz_id):
    txt = open(dat_path, 'r', errors='replace').read()
    # Find the last line matching node id rpz_id inside the RF table
    pat = re.compile(r'^\s*' + str(rpz_id) + r'\s+([-+0-9.E]+)\s+([-+0-9.E]+)\s+([-+0-9.E]+)', re.M | re.I)
    ms = pat.findall(txt)
    if not ms:
        return None
    rf1, rf2, rf3 = [float(x) for x in ms[-1]]
    return rf1, rf2, rf3

# Map type -> (z_prefix, shear_prefix)
JOBS = {
    'gyroid':   ('pbc_gyroid_040_z',       'pbc_gyroid_040_shear13'),
    'diamond':  ('pbc_diamond_040_z',      'pbc_diamond_040_shear13'),
    'schwarzp': ('pbc_schwarzp_040_v32_z', 'pbc_schwarzp_040_v32_shear13'),
    'iwp':      ('pbc_iwp_040_z',          'pbc_iwp_040_shear13'),
}

res = {}
for t, (jz, js) in JOBS.items():
    entry = {}
    for kind, jname in (('z', jz), ('shear13', js)):
        st_p = os.path.join(HERE, jname + '_stats.json')
        dat_p = os.path.join(HERE, jname + '.dat')
        sta_p = os.path.join(HERE, jname + '.sta')
        if not (os.path.isfile(st_p) and os.path.isfile(dat_p) and os.path.isfile(sta_p)):
            continue
        if 'COMPLETED SUCCESSFULLY' not in open(sta_p).read():
            continue
        st = json.load(open(st_p))
        side = float(st['side'])
        vol = side ** 3
        rpz = st['rp_nodes']['RPZ']
        rf = read_rp_rf(dat_p, rpz)
        if rf is None:
            continue
        entry['rho'] = st['rho_achieved']
        entry['vpc'] = st['vpc']
        entry['elements'] = st['elements']
        if kind == 'z':
            entry['E'] = abs(rf[2]) / vol / 0.005
            entry['RF_RPZ_3'] = rf[2]
        else:
            entry['G'] = abs(rf[0]) / vol / 0.005
            entry['RF_RPZ_1'] = rf[0]
    if 'E' in entry and 'G' in entry:
        g_iso = entry['E'] / (2.0 * (1.0 + 0.30))
        entry['G_over_E'] = round(entry['G'] / entry['E'], 5)
        entry['G_over_Giso_nu03'] = round(entry['G'] / g_iso, 4)
        # Zener anisotropy ratio A = 2*G*(1+nu)/E
        entry['zener_A_nu03'] = round(entry['G'] / g_iso, 4)
    if entry:
        res[t] = entry

out_json = os.path.join(HERE, 'PBC_SUMMARY.json')
json.dump(res, open(out_json, 'w'), indent=2)

lines = [
    '# Periodic Boundary Condition (PBC) RVE Benchmark (rho ~ 0.40)',
    '',
    'Ti-6Al-4V walls (`E_s = 113,763 MPa`, `nu_s = 0.35`), 2x2x2 unit cells (`L = 4 mm`, `side = 8 mm`, `V = 512 mm^3`), applied macro strain `0.005`.',
    'Formulas (work-conjugate `RF_RP = sigma * V`): `E_z = |RF_RPZ,3| / (V * 0.005)`, `G_13 = |RF_RPZ,1| / (V * 0.005)`.',
    '',
    '| TPMS | vpc | Achieved rho | Elements | E_z (MPa) | G_13 (MPa) | G_13 / E_z | G_13 / G_iso (nu=0.30) |',
    '|---|---:|---:|---:|---:|---:|---:|---:|',
]
for t in ('gyroid', 'diamond', 'iwp', 'schwarzp'):
    if t not in res:
        continue
    d = res[t]
    E = d.get('E', 0.0)
    G = d.get('G', 0.0)
    lines.append('| %s | %d | %.4f | %d | %.1f | %.1f | %.4f | %.3f |' % (
        t, d.get('vpc', 0), d.get('rho', 0.0), d.get('elements', 0), E, G,
        d.get('G_over_E', 0.0), d.get('G_over_Giso_nu03', 0.0)))

out_md = os.path.join(HERE, 'PBC_REPORT.md')
open(out_md, 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
