# Count distorted elements per instance (skin / lattice) from each cycle-8 job .dat (python check_distorted_elements.py)
import os, re, json
PROJECT_ROOT = os.environ.get(
    'LATTICE_PROJECT_ROOT',
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
)
ROOT = os.path.join(PROJECT_ROOT, 'cycles', 'cycle8_real_lattice')
out = {}
for d in sorted(os.listdir(ROOT)):
    m = re.match(r'(gyroid|diamond|iwp|schwarzp)(_coarse|_test)$', d)
    dat = os.path.join(ROOT, d, 'c8_%s.dat' % (m.group(1) if m else ''))
    if not m or not os.path.exists(dat):
        continue
    rows = re.findall(r'^\s+(SKIN-1|LATTICE-1)\.(\d+)\s+([\d.Ee+-]+)\s+([\d.]+)\s+([\d.]+)', open(dat, errors='ignore').read(), re.M)
    tot = re.search(r'(\d+) elements are distorted', open(dat, errors='ignore').read())
    r = {'reported_total': int(tot.group(1)) if tot else 0}
    for inst in ('SKIN-1', 'LATTICE-1'):
        q = [float(x[2]) for x in rows if x[0] == inst]
        r[inst] = dict(listed=len(q), worst_quality=min(q) if q else None, below_0_01=len([v for v in q if v < 0.01]))
    out[d] = r
    print(d, r)
json.dump(out, open(os.path.join(ROOT, 'DISTORTION_CHECK.json'), 'w'), indent=1)
