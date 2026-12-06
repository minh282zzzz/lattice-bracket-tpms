# -*- coding: utf-8 -*-
"""Step C: Goodman fatigue screen of C10 (load cycles 0 -> F, R = 0).
Endurance limits (R = -1, as-built and ground LPBF Ti-6Al-4V, stress relieved): Asherloo et al.,
Addit. Manuf. 59 (2022) 103117, doi 10.1016/j.addma.2022.103117 -- as-built 150 MPa, fatigue limits 150-200 MPa.
shortcut: sigma_y used in place of UTS in Goodman (conservative, Soderberg-like); no size/notch/defect factors.
"""
import json, sys
SY = 882.528
SE = {'as-built (150 MPa)': 150.0, 'ground (200 MPa)': 200.0}
V = json.load(open(sys.argv[1]))['stress_and_sf']

def n_goodman(smax, se, su=SY):
    sa = sm = smax / 2.0                      # R = 0
    return 1.0 / (sa / se + sm / su)

assert abs(n_goodman(2 * 100.0, 100.0, 1e12) - 1.0) < 1e-9   # self-check: pure amplitude at Se -> n = 1
rows = []
for inst in ('SKIN-1', 'LATTICE-1'):
    d = V[inst]
    for key in ('max_ip_mises_MPa', 'p999_elmax_MPa', 'p99_elmax_MPa'):
        if key in d:
            for name, se in SE.items():
                n = n_goodman(d[key], se)
                rows.append((inst, key, d[key], name, round(n, 3), round(min(1.0, n), 3)))
print('| part | stat | sigma_max MPa | surface | n_Goodman at 1e7 | allowed load fraction |')
print('|---|---|---|---|---|---|')
for r in rows:
    print('| %s | %s | %.1f | %s | %.3f | %.3f |' % r)
