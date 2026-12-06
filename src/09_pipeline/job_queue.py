#!/usr/bin/env python
"""simpipe - one CLI for the disk-safe Abaqus pipeline on this PC.

  python job_queue.py status [workdir]                      running Abaqus jobs, C:/D: free, lane logs
  python job_queue.py preflight <job.inp> [--scratch D:] [...] disk + time estimate (exit 2 = blocked)
  python job_queue.py run <lane> <workdir> <minGB> <c|d> "<cmd>" ["<cmd>" ...]
                                                          queue jobs in one lane (background it yourself)
  python job_queue.py dashboard [workdir]                   rebuild RESULTS_DASHBOARD.md from result JSONs
  python job_queue.py clean <folder>                        delete Abaqus scratch files only (keeps odb/dat/inp/json)
"""
from __future__ import print_function
import glob
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRATCH_EXT = ('.prt', '.com', '.sim', '.mdl', '.stt', '.res', '.abq', '.pac', '.sel', '.023', '.ipm', '.rec')
DEFAULT_WD = os.environ.get('LATTICE_PROJECT_ROOT', os.path.abspath(os.path.join(HERE, '..', '..')))
# Git Bash, not C:\Windows\System32\bash.exe (WSL fallback); env SIMPIPE_BASH overrides.
BASH = os.environ.get('SIMPIPE_BASH') or next((p for p in (r'C:\Program Files\Git\bin\bash.exe', r'D:\Git\Git\bin\bash.exe',
                                                          r'D:\Git\Git\usr\bin\bash.exe',
                                                          r'C:\Program Files\Git\usr\bin\bash.exe') if os.path.exists(p)),
                                               getattr(shutil, 'which', lambda x: None)('bash') or 'bash')


def free_gb(drive):
    return shutil.disk_usage(drive).free / 1e9


def status(wd):
    print('Disk free: C: %.0f GB | D: %.0f GB' % (free_gb('C:\\'), free_gb('D:\\')))
    out = subprocess.run(['tasklist'], capture_output=True, text=True).stdout
    jobs = [l.split()[0] for l in out.splitlines() if l.lower().startswith(('abqcaek', 'standard', 'explicit'))]
    print('Abaqus processes: %s' % (', '.join(jobs) if jobs else 'none'))
    for log in sorted(glob.glob(os.path.join(wd, 'lane_*.log'))):
        lines = [l.rstrip() for l in open(log, errors='replace') if l.startswith(('START', 'END', 'STOP'))]
        print('%-28s %s' % (os.path.basename(log), lines[-1] if lines else '(empty)'))


def clean(folder):
    n = 0
    for f in glob.glob(os.path.join(folder, '*')):
        if f.lower().endswith(SCRATCH_EXT) or os.path.basename(f).startswith('abaqus.rpy'):
            try:
                os.remove(f)
                n += 1
            except OSError:
                pass  # file still open by a running job
    print('removed %d scratch files from %s' % (n, folder))


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    cmd, args = argv[0], argv[1:]
    if cmd == 'status':
        status(args[0] if args else DEFAULT_WD)
        return 0
    if cmd == 'preflight':
        return subprocess.call([sys.executable, os.path.join(HERE, 'estimate_job_resources.py')] + args)
    if cmd == 'run':
        if len(args) < 5:
            print('usage: run <lane> <workdir> <minGB> <c|d> "<cmd>" ...')
            return 1
        lane, wd, gb, drv = args[:4]
        return subprocess.call([BASH, os.path.join(HERE, 'job_lane.sh').replace('\\', '/'), lane,
                                wd.replace('\\', '/'), gb, '/' + drv.lower().rstrip(':'), '--'] + args[4:])
    if cmd == 'dashboard':
        wd = args[0] if args else DEFAULT_WD
        return subprocess.call([sys.executable, 'build_results_dashboard.py'], cwd=wd)
    if cmd == 'clean':
        clean(args[0])
        return 0
    print('unknown command %r\n%s' % (cmd, __doc__))
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
