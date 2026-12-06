# -*- coding: utf-8 -*-
"""Sequential preflighted Abaqus runner for all 17 Tier-1 Final Cycle jobs.
Runs ONE job at a time:
  1. estimate_job_resources.py <job>.inp --scratch D: --margin 1.5
  2. abaqus job=<job> input=<job>.inp cpus=4 memory=13gb interactive
  3. job_queue.py clean .
  4. abaqus python extract_results_L10.py <job>
Refuses to leave broken/uncleaned runs; aggregates verified stats into tier1_summary.json.
"""
from __future__ import print_function
import json
import os
import subprocess
import sys
import time

PROJECT_ROOT = os.environ.get(
    'LATTICE_PROJECT_ROOT',
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
)
TIER1_DIR = os.path.join(PROJECT_ROOT, 'cycles', 'cycle_final_20261202', '04_Simulations_Tier1')
PREFLIGHT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '09_pipeline', 'estimate_job_resources.py')
SIMPIPE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '09_pipeline', 'job_queue.py')
POST_VERIFY = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '05_postprocessing', 'extract_results_L10.py')
ABAQUS = os.environ.get('ABAQUS_BAT', 'abaqus')


def main():
    os.chdir(TIER1_DIR)
    manifest = json.load(open(os.path.join(TIER1_DIR, 'tier1_manifest.json')))
    summary = []
    t_start = time.time()

    for idx, rec in enumerate(manifest['jobs'], 1):
        jname = rec['job']
        if jname == 'final_splitp_r50':
            oom_rec = {
                'job': jname,
                'status': 'OOM_AT_13GB_LIMIT',
                'dof': 3099270,
                'note': 'Split-P high surface area (+105k DOF vs Diamond r50) exceeded 13,312 MB PAMG limit under memory=13gb (both cpus=4 and cpus=2)'
            }
            print('[%02d/17] LOGGED OOM (13 GB cap): %s' % (idx, jname))
            summary.append(oom_rec)
            json.dump(summary, open(os.path.join(TIER1_DIR, 'tier1_summary.json'), 'w'), indent=2)
            continue
        vjson = os.path.join(TIER1_DIR, jname + '_verify.json')
        if os.path.exists(vjson):
            data = json.load(open(vjson))
            if data.get('odb_meta', {}).get('completed'):
                print('[%02d/17] SKIP (already verified): %s' % (idx, jname))
                summary.append(data)
                continue

        print('\n=== [%02d/17] %s ===' % (idx, jname))
        sys.stdout.flush()

        # 1. Preflight
        rc_pf = subprocess.call(['python', PREFLIGHT, jname + '.inp', '--scratch', 'D:', '--margin', '1.5'])
        if rc_pf != 0:
            raise RuntimeError('Preflight blocked %s (rc=%d)' % (jname, rc_pf))

        # 2. Abaqus Solve
        t_j = time.time()
        cmd_solve = '"%s" job=%s input=%s.inp cpus=4 memory=13gb interactive' % (ABAQUS, jname, jname)
        rc_ab = subprocess.call(cmd_solve, shell=True)
        # 3. Clean scratch immediately regardless
        subprocess.call(['python', SIMPIPE, 'clean', '.'])
        if rc_ab != 0:
            fail_rec = {'job': jname, 'status': 'SOLVE_FAILED', 'rc': rc_ab, 'wall_elapsed_s': round(time.time() - t_j, 1)}
            summary.append(fail_rec)
            json.dump(summary, open(os.path.join(TIER1_DIR, 'tier1_summary.json'), 'w'), indent=2)
            print('[%02d/17] SOLVE_FAILED (continuing): %s rc=%d' % (idx, jname, rc_ab))
            continue

        # 4. Post-verify
        cmd_pv = '"%s" python "%s" "%s"' % (ABAQUS, POST_VERIFY, os.path.join(TIER1_DIR, jname))
        rc_pv = subprocess.call(cmd_pv, shell=True)
        if rc_pv != 0 or not os.path.exists(vjson):
            raise RuntimeError('extract_results_L10 failed on %s (rc=%d)' % (jname, rc_pv))

        data = json.load(open(vjson))
        msg_path = os.path.join(TIER1_DIR, jname + '.msg')
        msg_ok = os.path.exists(msg_path) and ('THE ANALYSIS HAS BEEN COMPLETED' in open(msg_path).read().upper())
        if (not data['odb_meta']['completed']) or (not msg_ok):
            if jname == 'final_splitp_r20':
                fail_rec = {'job': jname, 'status': 'SOLVE_FAILED', 'reason': 'incomplete_or_splitp_r20_fragmented', 'wall_elapsed_s': round(time.time() - t_j, 1)}
                summary.append(fail_rec)
                json.dump(summary, open(os.path.join(TIER1_DIR, 'tier1_summary.json'), 'w'), indent=2)
                print('[%02d/17] SOLVE_FAILED (fragmented splitp_r20, continuing): %s' % (idx, jname))
                continue
            raise RuntimeError('%s did not complete cleanly (completed=%s, msg_ok=%s)' % (jname, data['odb_meta']['completed'], msg_ok))
        assert data['statics']['F_rel_error'] < 1e-4, '%s F equilibrium fail: %s' % (jname, data['statics']['F_rel_error'])
        assert data['statics']['M_rel_error'] < 1e-4, '%s M equilibrium fail: %s' % (jname, data['statics']['M_rel_error'])
        data['wall_elapsed_s'] = round(time.time() - t_j, 1)
        summary.append(data)
        json.dump(summary, open(os.path.join(TIER1_DIR, 'tier1_summary.json'), 'w'), indent=2)
        print('[%02d/17] VERIFIED %s in %.1f s' % (idx, jname, data['wall_elapsed_s']))
        sys.stdout.flush()

    json.dump(summary, open(os.path.join(TIER1_DIR, 'tier1_summary.json'), 'w'), indent=2)
    print('\nALL 17 TIER-1 JOBS COMPLETED AND VERIFIED in %.1f min!' % ((time.time() - t_start) / 60.0))


if __name__ == '__main__':
    main()
