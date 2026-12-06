# -*- coding: utf-8 -*-
"""Read JSON results only; Python 2.7/3. Never launch a solver or overwrite files.

Run from any directory. Outputs go beside this script (combined < 2 MB).
Remove/archive prior dashboard outputs yourself before generating a new snapshot.
"""
from __future__ import division, print_function

import ctypes
import datetime
import glob
import io
import json
import math
import os
import shutil
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = ['bracket_opt_sy_new', 'bracket_opt_shellfb_new',
        'bracket_opt_shellfb_ring_new', 'bracket_opt_latticeonly_new',
        'bracket_opt_latticeonly_aniso_new']
FUSION = os.environ.get(
    'BRACKET_CAD_DIR',
    os.path.join(os.path.expanduser('~'), 'Desktop', 'Bracket_A_TopOpt_Ti64', '03_abaqus', 'fusion_match')
)
LIMIT = 2000000
try:
    text_type = unicode
except NameError:
    text_type = str


def mapping(value):
    return value if isinstance(value, dict) else {}


def records(value):
    return [r for r in value if isinstance(r, dict)] if isinstance(value, list) else []


def number(value):
    try:
        value = float(value)
        return value if not (math.isnan(value) or math.isinf(value)) else None
    except (TypeError, ValueError, OverflowError):
        return None


def cell(value):
    if value is None:
        return 'pending'
    if isinstance(value, (dict, list)):
        value = json.dumps(value, sort_keys=True, ensure_ascii=True)
    elif isinstance(value, float):
        value = '%.6g' % value if number(value) is not None else 'pending'
    return text_type(value).replace('|', '\\|').replace('\r', ' ').replace('\n', ' ')


def load_json(path, notes):
    try:
        with io.open(path, 'r', encoding='utf-8-sig') as stream:
            return json.load(stream)
    except (IOError, OSError, ValueError, UnicodeError) as exc:
        notes.append('%s: pending (%s)' % (path, exc))
        return None


def final_record(history, summary):
    # Keep both final records visible in the report if a run is still updating.
    latest = mapping(summary).get('final')
    return mapping(latest) or (history[-1] if history else {})


def table(lines, headers, rows):
    lines.extend(['', '| ' + ' | '.join(headers) + ' |',
                  '| ' + ' | '.join(['---'] * len(headers)) + ' |'])
    for row in rows:
        lines.append('| ' + ' | '.join(cell(v) for v in row) + ' |')
    lines.append('')


def folder_size(path):
    if not os.path.isdir(path):
        return None
    errors = []
    size = 0
    for root, dirs, files in os.walk(path, onerror=errors.append, followlinks=False):
        for name in files:
            try:
                size += os.path.getsize(os.path.join(root, name))
            except OSError as exc:
                errors.append(exc)
    return '%.4f%s' % (size / 1e9, ' (partial; unreadable files)' if errors else '')


def free_gb(path):
    try:
        if os.name == 'nt':
            available = ctypes.c_ulonglong()
            if not ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                    text_type(path), ctypes.byref(available), None, None):
                return None
            return available.value / 1e9
        if not os.path.exists(path):
            return None
        stats = os.statvfs(path)
        return stats.f_bavail * stats.f_frsize / 1e9
    except (OSError, AttributeError):
        return None


def new_file(path, payload):
    # O_EXCL also protects against another process creating the output meanwhile.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_BINARY', 0))
    with os.fdopen(fd, 'wb') as stream:
        stream.write(payload)


def plot(runs):
    cache = tempfile.mkdtemp(prefix='dashboard_mpl_', dir=HERE)
    previous = os.environ.get('MPLCONFIGDIR')
    os.environ['MPLCONFIGDIR'] = cache
    try:
        import matplotlib
        matplotlib.use('Agg')
        from matplotlib.figure import Figure
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        fig = Figure(figsize=(8, 5))
        FigureCanvasAgg(fig)
        ax = fig.add_subplot(111)
        points = 0
        for index, (name, rec) in enumerate(runs):
            mass = number(rec.get('total_mass_kg'))
            if mass is None:
                continue
            color = ['b', 'g', 'r', 'c', 'm'][index]
            for key, marker, label in [('shell_SF', 'o', 'shell SF'),
                                       ('core_min_SF', '^', 'core min SF')]:
                sf = number(rec.get(key))
                if sf is not None:
                    ax.scatter([mass], [sf], marker=marker, color=color,
                               label=name.replace('bracket_opt_', '') + ': ' + label)
                    points += 1
        ax.axhline(1.0, color='0.5', linestyle='--', linewidth=1)
        ax.set_xlabel('Total mass (kg)')
        ax.set_ylabel('Safety factor')
        ax.set_title('Latest available bracket results')
        if points:
            ax.legend(fontsize=7, loc='best')
        else:
            ax.text(0.5, 0.5, 'pending: no mass/SF pairs', transform=ax.transAxes,
                    horizontalalignment='center')
        fig.tight_layout()
        output = io.BytesIO()
        fig.savefig(output, format='png', dpi=110)
        return output.getvalue()
    finally:
        if previous is None:
            os.environ.pop('MPLCONFIGDIR', None)
        else:
            os.environ['MPLCONFIGDIR'] = previous
        # Only this newly created temporary directory is removed.
        shutil.rmtree(cache)


def self_check():
    assert final_record([], {}) == {}
    assert final_record([{'shell_SF': 0}], {})['shell_SF'] == 0
    assert final_record([{'job': 'old'}], {'final': {'job': 'new'}})['job'] == 'new'
    assert records([None, 3, {'saturated': False}]) == [{'saturated': False}]
    assert cell(None) == 'pending' and cell(False) == 'False'
    assert number('NaN') is None and number('bad') is None


def main():
    self_check()
    md_path = os.path.join(HERE, 'RESULTS_DASHBOARD.md')
    png_path = os.path.join(HERE, 'dashboard_mass_vs_SF.png')
    if os.path.lexists(md_path) or os.path.lexists(png_path):
        print('No files written: dashboard output already exists; refusing to overwrite.')
        return
    notes, runs, histories, sizes = [], [], [], []
    lines = ['# Results dashboard', '', 'Snapshot: ' + datetime.datetime.now().isoformat(),
             '', 'JSON snapshot only; no solver or ODB access. Missing/unreadable data = pending.',
             'Final summary record is preferred; final history record is shown separately below.',
             'GB means 1,000,000,000 bytes.']
    keys = ['total_mass_kg', 'core_mass_kg', 'stiffness_N_per_mm', 'max_U_mm',
            'shell_max_MPa', 'shell_p999_MPa', 'shell_SF', 'core_min_SF']
    rows = []
    for name in RUNS:
        path = os.path.join(HERE, name)
        raw_history = load_json(os.path.join(path, 'opt_history.json'), notes)
        raw_summary = load_json(os.path.join(path, 'final_zone_summary.json'), notes)
        history, summary = records(raw_history), mapping(raw_summary)
        rec = final_record(history, summary)
        status = 'available' if history and mapping(summary.get('final')) else 'pending (partial)' if rec else 'pending'
        rows.append([name, status, rec.get('job')] + [rec.get(k) for k in keys])
        runs.append((name, rec))
        histories.append((name, history, summary))
        sizes.append((name, folder_size(path)))
    lines.append('\n## Optimization final results')
    table(lines, ['Run', 'Status', 'Job', 'Total kg', 'Core kg', 'Stiffness N/mm',
                  'Max U mm', 'Shell max vM MPa', 'Shell p99.9 MPa', 'Shell SF', 'Core min SF'], rows)
    lines.append('## Final history records')
    table(lines, ['Run', 'Last history job'] + keys,
          [[name, history[-1].get('job')] + [history[-1].get(k) for k in keys]
           if history else [name] + [None] * (len(keys) + 1)
           for name, history, summary in histories])
    lines.append('## Zone element counts')
    zone_rows = []
    for (name, rec), (_, history, summary) in zip(runs, histories):
        zones = mapping(rec.get('zones'))
        bboxes = mapping(summary.get('zone_bboxes'))
        names = sorted(set(zones) | set(bboxes))
        for zone in names:
            zone_rows.append([name, zone, mapping(zones.get(zone)).get('elems'),
                              mapping(bboxes.get(zone)).get('count')])
        if not names:
            zone_rows.append([name, None, None, None])
    table(lines, ['Run', 'Zone', 'Final record elems', 'Summary bbox count'], zone_rows)
    lines.append('## Saturation per iteration (when recorded)')
    saturation = []
    for name, history, summary in histories:
        found = False
        for index, rec in enumerate(history):
            if 'saturated' in rec:
                saturation.append([name, rec.get('job', index), rec['saturated']])
                found = True
        if not found:
            saturation.append([name, None, None])
    table(lines, ['Run', 'Iteration/job', 'saturated'], saturation)
    sweep_path = os.path.join(HERE, 'rve_sweep')
    sweep = mapping(load_json(os.path.join(sweep_path, 'rve_sweep_summary.json'), notes))
    sizes.append(('rve_sweep', folder_size(sweep_path)))
    compression = records(sweep.get('z_compression'))
    compression.sort(key=lambda rec: number(rec.get('eps_y')) if number(rec.get('eps_y')) is not None else -float('inf'), reverse=True)
    lines.append('## RVE z compression (eps_y descending)')
    table(lines, ['Rank', 'Name', 'rho', 'eps_y', 'E_star MPa', 'sigma_y_max MPa'],
          [[i + 1, r.get('name'), r.get('rho'), r.get('eps_y'), r.get('E_star_MPa'),
            r.get('sigma_y_max')] for i, r in enumerate(compression)] or [[None] * 6])
    lines.append('## RVE shear')
    table(lines, ['Name', 'rho', 'G_star MPa'],
          [[r.get('name'), r.get('rho'), r.get('G_star_MPa')]
           for r in records(sweep.get('shear'))] or [[None] * 3])
    lines.append('## Fusion mesh seeds')
    fusion_rows = []
    for seed in sorted(glob.glob(os.path.join(FUSION, 'seed_*'))):
        if not os.path.isdir(seed):
            continue
        rec = mapping(load_json(os.path.join(seed, 'bracket_fusion_match_results.json'), notes))
        fusion_rows.append([os.path.basename(seed), 'available' if rec else 'pending',
                            rec.get('seed_mm'), rec.get('elements'), rec.get('max_U_mm'),
                            mapping(rec.get('SHELL')).get('max_mises_MPa'),
                            mapping(rec.get('SHELL')).get('p999_mises_MPa'),
                            mapping(rec.get('CORE')).get('max_mises_MPa')])
        sizes.append((seed.replace('\\', '/'), folder_size(seed)))
    table(lines, ['Seed folder', 'Status', 'seed mm', 'Elements', 'Max U mm',
                  'Shell max MPa', 'Shell p99.9 MPa', 'Core max MPa'],
          fusion_rows or [['seed_*', 'pending'] + [None] * 6])
    lines.extend(['Source: `' + FUSION + '/seed_*/bracket_fusion_match_results.json`',
                  '', '## Disk usage'])
    table(lines, ['Drive', 'Free GB'], [(drive, free_gb(drive)) for drive in ['C:/', 'D:/']])
    table(lines, ['Run folder', 'Size GB (logical file sizes)'], sizes)
    lines.append('## Related reports')
    for name in ['HOTSPOTS_shellfb.md', 'PRINCIPAL_DIRS.md']:
        lines.append('- [%s](%s)' % (name, name) if os.path.isfile(os.path.join(HERE, name))
                     else '- %s: pending' % name)
    png = None
    try:
        png = plot(runs)
        if len(png) > LIMIT // 2:
            raise ValueError('PNG exceeds 1 MB budget')
        lines.extend(['', '![Mass versus safety factor](dashboard_mass_vs_SF.png)'])
    except Exception as exc:
        png = None
        lines.extend(['', 'Plot pending: ' + cell(exc)])
    if notes:
        lines.extend(['', '## Pending input details', ''])
        lines.extend('- ' + cell(note) for note in notes)
    payload = ('\n'.join(lines) + '\n').encode('utf-8')
    if len(payload) + len(png or b'') >= LIMIT:
        print('No files written: dashboard exceeds 2 MB budget.')
        return
    # Write Markdown first so a plotting/output failure cannot prevent the report.
    new_file(md_path, payload)
    print('Wrote RESULTS_DASHBOARD.md (%d bytes)' % len(payload))
    if png:
        try:
            new_file(png_path, png)
            print('Wrote dashboard_mass_vs_SF.png (%d bytes)' % len(png))
        except OSError as exc:
            print('PNG pending:', exc)
    print('Optimization runs: %d available, %d pending' %
          (sum(bool(rec) for name, rec in runs), sum(not bool(rec) for name, rec in runs)))
    print('RVE compression: %d; shear: %d; fusion seeds: %d' %
          (len(compression), len(records(sweep.get('shear'))), len(fusion_rows)))


if __name__ == '__main__':
    try:
        main()
    except (IOError, OSError) as exc:
        print('Dashboard pending:', exc)
