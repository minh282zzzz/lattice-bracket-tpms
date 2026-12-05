#!/usr/bin/env python
"""Read-only, streaming disk/time preflight; Python 2.7 and Python 3, stdlib only.

Usage: python estimate_job_resources.py job.inp --scratch D: --margin 1.5
       python estimate_job_resources.py --selftest

Memory-to-minimize-I/O is a scratch proxy, not measured scratch consumption.
ODB defaults to 15 frames: 663000 * 43 * 15 = 427.635 decimal MB (~432 MB).
"""
from __future__ import print_function

import argparse
from datetime import datetime, timedelta
import io
import math
import os
import re
import shutil
import sys
import tempfile


TET_REFERENCE = ((2860000, 49697, 3534), (827000, 9878, 1115),
                 (14500000, 419390, 14837))
HEX_REFERENCE = (300000, 2399, 347)
TET_TIME_REFERENCE = ((827000, 1.7), (2860000, 10.0))  # DOF, solve minutes; 4 CPUs.


def power_fit(points):
    xs = [math.log(x) for x, y in points]
    ys = [math.log(y) for x, y in points]
    xm, ym = sum(xs) / len(xs), sum(ys) / len(ys)
    b = sum((x - xm) * (y - ym) for x, y in zip(xs, ys)) / sum(
        (x - xm) ** 2 for x in xs)
    return math.exp(ym - b * xm), b


def keyword(line):
    fields = re.split(r''',(?=(?:[^"']|"[^"]*"|'[^']*')*$)''', line)
    params = {}
    for field in fields[1:]:
        key, sep, value = field.partition('=')
        if sep:
            params[key.strip().upper()] = value.strip().strip('"\'')
    return fields[0].strip().upper(), params


def expanded_lines(path, active=None):
    """Expand includes without retaining mesh data; detect only active cycles."""
    active = set() if active is None else active
    path = os.path.realpath(os.path.abspath(path))
    identity = os.path.normcase(path)
    if identity in active:
        raise ValueError('Include cycle: ' + path)
    active.add(identity)
    try:
        with io.open(path, 'r', encoding='utf-8-sig', errors='replace') as handle:
            header = ''
            for raw in handle:
                line = raw.strip()
                if not line or line.startswith('**'):
                    continue
                if header:
                    if line.startswith('*'):
                        raise ValueError('Unfinished keyword continuation in ' + path)
                    line = header + line
                    header = ''
                if line.startswith('*'):
                    if line.endswith(','):
                        header = line
                        continue
                    name, params = keyword(line)
                    if name == '*INCLUDE':
                        target = params.get('INPUT')
                        if not target:
                            raise ValueError('*Include requires INPUT in ' + path)
                        for item in expanded_lines(os.path.join(os.path.dirname(path), target), active):
                            yield item
                        continue
                yield line, path
            if header:
                raise ValueError('Unfinished keyword continuation in ' + path)
    finally:
        active.remove(identity)


def parse_mesh(path):
    """Count records, keeping only per-part/type totals, never node/element lists."""
    parts, instances = {}, {}
    outside = [0, {}]
    current = outside
    mode, element_type, pending, expected = None, None, 0, None
    for line, source in expanded_lines(path):
        if line.startswith('*'):
            if pending:
                raise ValueError('Incomplete mesh record before %s in %s' % (line, source))
            name, params = keyword(line)
            mode = None
            if name in ('*NGEN', '*NFILL', '*NCOPY', '*ELGEN', '*ELCOPY', '*IMPORT'):
                raise ValueError('%s needs an expanded mesh to count reliably' % name)
            if name == '*PART':
                part = params.get('NAME', '').upper()
                if not part or part in parts:
                    raise ValueError('Missing or repeated part name in ' + source)
                current = parts[part] = [0, {}]
            elif name == '*END PART':
                current = outside
            elif name == '*INSTANCE' and 'PART' in params:
                part = params['PART'].upper()
                instances[part] = instances.get(part, 0) + 1
            elif name == '*NODE':
                if 'INPUT' in params:
                    raise ValueError('Use *Include for external node data')
                mode, expected = 'node', None
            elif name == '*ELEMENT':
                if 'INPUT' in params:
                    raise ValueError('Use *Include for external element data')
                element_type = params.get('TYPE', '').upper()
                if not element_type:
                    raise ValueError('*Element requires TYPE in ' + source)
                match = re.match(r'^C3D(\d+)', element_type)
                expected = 1 + int(match.group(1)) if match else None
                mode = 'element'
            continue
        if mode is None:
            continue
        fields = line.rstrip(',').split(',')
        if not pending:
            if int(fields[0]) <= 0:
                raise ValueError('Mesh labels must be positive in ' + source)
        pending += len(fields)
        if mode == 'element' and expected is not None:
            if pending > expected:
                raise ValueError('Too many connectivity entries for %s in %s' % (element_type, source))
            if pending < expected:
                continue
        elif line.endswith(',') and (mode != 'node' or pending < 4):
            continue
        if mode == 'node':
            if pending > 4:
                raise ValueError('Too many node coordinates in ' + source)
            current[0] += 1
        else:
            counts = current[1]
            counts[element_type] = counts.get(element_type, 0) + 1
        pending = 0
    if pending:
        raise ValueError('Incomplete mesh record at end of input')
    if instances and any(part not in parts for part in instances):
        raise ValueError('Instance refers to an undefined part')
    nodes, elements = outside
    for part, (part_nodes, counts) in parts.items():
        copies = instances.get(part, 0) if instances else 1
        nodes += copies * part_nodes
        for kind, count in counts.items():
            elements[kind] = elements.get(kind, 0) + copies * count
    return nodes, elements


def estimate(dof, elements, frames):
    unsupported = [kind for kind in elements if not re.match(r'^C3D(?:10|8)(?:R|H|I|M)*$', kind)]
    if unsupported:
        raise ValueError('Calibration supports C3D10/C3D8 families only: ' + ', '.join(unsupported))
    if dof <= 0 or not sum(elements.values()):
        raise ValueError('No explicit solid mesh found')
    if any(kind.startswith('C3D10') for kind in elements):
        # shortcut: mixed meshes use the tetra fit for all DOF; recalibrate for mixed workloads.
        scratch_a, scratch_b = power_fit([(r[0], r[1]) for r in TET_REFERENCE])
        ram_a, ram_b = power_fit([(r[0], r[2]) for r in TET_REFERENCE])
        scratch, ram = scratch_a * dof ** scratch_b, ram_a * dof ** ram_b
    else:
        # shortcut: one hex reference permits linear scaling only; refit with more measurements.
        scratch = HEX_REFERENCE[1] * (float(dof) / HEX_REFERENCE[0])
        ram = HEX_REFERENCE[2] * (float(dof) / HEX_REFERENCE[0])
    return ram, scratch, sum(elements.values()) * 43.0 * frames / 1e6


def solve_minutes(dof, elements):
    if any(kind.startswith('C3D10') for kind in elements):
        a, b = power_fit(TET_TIME_REFERENCE)
        return a * dof ** b
    # shortcut: one C3D8 timing permits linear scaling; refit with more measurements.
    return 0.2 * dof / 300000.0


def disk_free(path):
    if hasattr(shutil, 'disk_usage'):
        try:
            return shutil.disk_usage(path).free
        except (OSError, AttributeError, NotImplementedError):
            if not hasattr(os, 'statvfs'):
                raise
    if hasattr(os, 'statvfs'):
        stat = os.statvfs(path)
        return stat.f_bavail * stat.f_frsize
    if os.name == 'nt':
        # Python 2.7 Windows has neither disk_usage nor statvfs.
        import ctypes
        free = ctypes.c_ulonglong()
        if not ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                ctypes.c_wchar_p(path), ctypes.byref(free), None, None):
            raise ctypes.WinError()
        return free.value
    raise OSError('No disk-space API available')


def disk_checks(scratch_free, result_free, scratch, odb, margin, same):
    combined = margin * (scratch + odb)
    scratch_need = combined if same else margin * scratch
    result_need = combined if same else margin * odb
    return (scratch_free >= scratch_need and result_free >= result_need,
            scratch_need, result_need)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inp', nargs='?')
    parser.add_argument('--scratch', help='Scratch drive/directory (default: input directory)')
    parser.add_argument('--margin', type=float, default=1.5)
    parser.add_argument('--frames', type=int, default=15,
                        help='ODB output frames (default: 15, matching the reference approximately)')
    parser.add_argument('--parallel', type=int, default=1, metavar='N',
                        help='Jobs sharing the CPU simultaneously; time multiplier (default: 1)')
    parser.add_argument('--iterations', type=int, default=1, metavar='K',
                        help='Optimizer solves per job (default: 1)')
    parser.add_argument('--selftest', action='store_true')
    args = parser.parse_args(argv)
    if args.selftest:
        selftest()
        return 0
    if not args.inp:
        parser.error('provide job.inp or --selftest')
    if not (args.margin >= 1 and not math.isinf(args.margin)) or args.frames < 1:
        parser.error('--margin must be finite and >= 1; --frames must be >= 1')
    if args.parallel < 1 or args.iterations < 1:
        parser.error('--parallel and --iterations must be >= 1')
    try:
        result_dir = os.path.dirname(os.path.abspath(args.inp))
        scratch_dir = args.scratch or result_dir
        if os.name == 'nt' and re.match(r'^[A-Za-z]:$', scratch_dir):
            scratch_dir += os.sep
        scratch_dir = os.path.abspath(scratch_dir)
        nodes, elements = parse_mesh(args.inp)
        dof = 3 * nodes
        ram, scratch, odb = estimate(dof, elements, args.frames)
        minutes = solve_minutes(dof, elements) * args.parallel
        total_minutes = minutes * args.iterations
        finish = datetime.now() + timedelta(minutes=total_minutes)
        scratch_free, result_free = disk_free(scratch_dir) / 1e6, disk_free(result_dir) / 1e6
        same = os.stat(scratch_dir).st_dev == os.stat(result_dir).st_dev
        fits, scratch_need, result_need = disk_checks(
            scratch_free, result_free, scratch, odb, args.margin, same)
        print('Abaqus/Standard direct solver preflight (MB = 1,000,000 bytes)')
        print('%-32s %s' % ('Metric', 'Value'))
        print('-' * 70)
        for kind in sorted(elements):
            print('%-32s %d' % ('Elements ' + kind, elements[kind]))
        for label, value in [('Elements total', sum(elements.values())), ('Nodes', nodes), ('DOF (3 per node)', dof)]:
            print('%-32s %d' % (label, value))
        for label, value in [('Est. min RAM (MB)', ram), ('Est. peak scratch (MB)', scratch),
                             ('Est. ODB (MB; %d frames)' % args.frames, odb),
                             ('Scratch free (MB)', scratch_free), ('Input drive free (MB)', result_free),
                             ('Required margin*(scratch+odb)', args.margin * (scratch + odb)),
                             ('Scratch drive required (MB)', scratch_need), ('Input drive required (MB)', result_need)]:
            print('%-32s %.3f' % (label, value))
        print('%-32s %.3f' % ('Est. solve time/job (min)', minutes))
        print('%-32s %.3f' % ('Est. total time (min)', total_minutes))
        print('%-32s %s' % ('Est. finish (local)', finish.strftime('%Y-%m-%d %H:%M:%S')))
        print('Timing: 4 CPUs; parallel=%d, iterations=%d; solve only (excludes CAE mesh/tagging).'
              % (args.parallel, args.iterations))
        print('Scratch: %s\nResults: %s' % (scratch_dir, result_dir))
        print('Drive layout: ' + ('shared (combined requirement)' if same else 'separate (per-drive requirements)'))
        print('VERDICT: ' + ('FITS (estimated disk space)' if fits else 'DOES NOT FIT'))
        print('Scratch is a memory-to-minimize-I/O proxy; ODB assumes S,U,RF at 43 bytes/element/frame.')
        print('Hex scaling is linear from one point; mixed meshes use the tetra fit for all DOF.')
        print('DOF ignores constraints; RAM availability is not checked; outputs are assumed beside the input.')
        return 0 if fits else 2
    except (IOError, OSError, ValueError, OverflowError, RuntimeError) as exc:
        print('ERROR: %s' % exc, file=sys.stderr)
        return 1


def selftest():
    for dof, minutes in ((827000, 1.7), (2860000, 10.0)):
        assert abs(solve_minutes(dof, {'C3D10': 1}) / minutes - 1.0) <= 0.25
    assert abs(solve_minutes(300000, {'C3D8R': 1}) - 0.2) < 1e-9
    assert abs(solve_minutes(600000, {'C3D8': 1}) - 0.4) < 1e-9
    for column in (1, 2):
        a, b = power_fit([(row[0], row[column]) for row in TET_REFERENCE])
        for row in TET_REFERENCE:
            assert abs(a * row[0] ** b / row[column] - 1.0) <= 0.25
    for dof, scratch, ram in TET_REFERENCE + (HEX_REFERENCE,):
        family = {'C3D8': 1} if dof == HEX_REFERENCE[0] else {'C3D10': 1}
        actual_ram, actual_scratch, odb = estimate(dof, family, 15)
        assert abs(actual_ram / ram - 1.0) <= 0.25
        assert abs(actual_scratch / scratch - 1.0) <= 0.25
        assert odb == 43 * 15 / 1e6
    assert abs(estimate(30, {'C3D10': 663000}, 15)[2] - 427.635) < 1e-6
    folder = tempfile.mkdtemp(prefix='abaqus_preflight_')
    try:
        os.mkdir(os.path.join(folder, 'sub'))
        fixtures = {
            'tiny.inp': '*Node\n' + ''.join('%d,0,0,0\n' % n for n in range(1, 11))
                        + '*Include,\n input="sub/mesh.txt"\n',
            'sub/mesh.txt': '*Element,\n type=c3d10\n1,1,2,3,4,5,\n'
                            '** comment inside connectivity\n6,7,8,9,10\n'
                            '*Include,input=hex.txt\n',
            'sub/hex.txt': '*Node\n11,0,\n0,0\n*Element,type=C3D8R\n'
                           '2,1,2,3,4,5,6,7,8,\n',
            'parts.inp': '*Part,name=block\n*Node\n'
                         + ''.join('%d,0,0,0\n' % n for n in range(1, 9))
                         + '*Element,type=C3D8\n1,1,2,3,4,5,6,7,8\n'
                           '*End Part\n*Assembly\n'
                           '*Instance,name=a,part=block\n*End Instance\n'
                           '*Instance,name=b,part=block\n*End Instance\n*End Assembly\n',
        }
        for name, content in fixtures.items():
            with io.open(os.path.join(folder, name), 'w', encoding='ascii') as handle:
                handle.write(content.decode('ascii') if isinstance(content, bytes) else content)
        nodes, elements = parse_mesh(os.path.join(folder, 'tiny.inp'))
        assert nodes == 11 and elements == {'C3D10': 1, 'C3D8R': 1}
        assert parse_mesh(os.path.join(folder, 'parts.inp')) == (16, {'C3D8': 2})
        with io.open(os.path.join(folder, 'cycle.inp'), 'w', encoding='ascii') as handle:
            handle.write(u'*Include,input=cycle.inp\n')
        try:
            parse_mesh(os.path.join(folder, 'cycle.inp'))
        except ValueError as exc:
            assert 'cycle' in str(exc).lower()
        else:
            raise AssertionError('Include cycle was accepted')
        assert disk_free(folder) > 0
        assert disk_checks(100, 100, 40, 20, 1.5, True) == (True, 90, 90)
        assert disk_checks(89, 89, 40, 20, 1.5, True)[0] is False
        assert disk_checks(60, 30, 40, 20, 1.5, False) == (True, 60, 30)
        assert disk_checks(100, 29, 40, 20, 1.5, False)[0] is False
    finally:
        shutil.rmtree(folder)
    print('Self-test passed: reference fits (including solve times), streaming includes/continuations, '
          'cycle rejection, disk space, shared/separate drive verdicts.')


if __name__ == '__main__':
    sys.exit(main())
