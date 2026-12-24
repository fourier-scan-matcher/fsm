#!/usr/bin/env python3
"""Compare the errors of our runs with Fig. 4 of the paper and with the raw logs of the authors.

Criterion (fixed before the first run):
 A  Paper, Fig. 4 (5 data sets, 30 configurations). For the quartiles, the median and the mean of the
    orientation and position errors of FSM (240 values), our value agrees when the difference is
    explained by the number of samples (4 standard errors; for a quantile q of level p, the share of
    our errors below q must be p) plus the reading error of the figure (0.5 drawing units:
    1.55 % for orientation, 0.0005 m for position). PASS: at least 95 % of the values agree.
 T  Paper, text: 72-74 % of the orientation errors are below 0.0625 deg at sigma 0.01 m and
    33-36 % at 0.20 m. PASS: all 12 configurations are in the range, +/- 4 standard errors and 0.5 points.
 B  Raw logs of the authors (censi scans, implm6, I = 5, 100 repetitions, 30 configurations), same test
    with 4 standard errors and no reading error. PASS: at least 95 % of the 240 values agree.
 C  include/fsm.h and the matcher of the test program give the same pose (1e-6 m, 1e-6 rad) for at
    least 99 % of the same scan pairs.
"""
import argparse
import csv
import os
import sys

import numpy as np

Z = 4.0
SETS = ['aces', 'fr079', 'intel', 'mit_csail', 'mit_killian']
DISP = [(0.05, 0.035), (0.10, 0.07), (0.15, 0.15), (0.20, 0.30), (0.20, 0.56), (0.20, 0.786)]
FILES = {'ori': 'orientation_errors.txt', 'pos': 'position_errors.txt'}
LEVELS = [('q1', 0.25), ('median', 0.50), ('q3', 0.75)]
N_PAPER = 454020


def conf(reps, iters, disp, sigma):
    return '{}_{}_{:.6f}_{:.6f}_{:.6f}_0.000000_0.000000_0.000000'.format(reps, iters, disp[0], disp[1], sigma)


def load(folder, metric):
    values = np.loadtxt(os.path.join(folder, 'errors', FILES[metric]), ndmin=1)
    return np.degrees(values) if metric == 'ori' else values


def share_ok(ours, ref_low, ref_high, p, n_ref):
    """Is p between the shares of our errors below the two ends of the reference value?"""
    se = np.sqrt(p * (1 - p) * (1.0 / len(ours) + 1.0 / n_ref))
    low, high = np.mean(ours < ref_low), np.mean(ours <= ref_high)
    return low - Z * se <= p <= high + Z * se


def compare(ours, ref, n_ref, reading):
    """ref: dict with q1, median, q3, mean; reading(value) gives the reading error of a value."""
    rows = []
    for name, p in LEVELS:
        value = ref[name]
        rows.append((name, float(np.percentile(ours, 100 * p)), value,
                     share_ok(ours, value - reading(value), value + reading(value), p, n_ref)))
    tol = Z * np.std(ours) * np.sqrt(1.0 / len(ours) + 1.0 / n_ref) + reading(ref['mean'])
    rows.append(('mean', float(np.mean(ours)), ref['mean'], abs(np.mean(ours) - ref['mean']) <= tol))
    return rows


def report(title, table, path):
    good = sum(r[-1] for r in table)
    with open(path, 'w') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('metric dxy dt sigma n value ours reference agrees'.split())
        writer.writerows(table)
    print('\n[demo] {}: {}/{} values agree ({:.1f} %)'.format(title, good, len(table), 100.0 * good / len(table)))
    for metric, unit in (('ori', 'deg'), ('pos', 'm')):
        for name in ('q1', 'median', 'q3', 'mean'):
            sel = [r for r in table if r[0] == metric and r[5] == name]
            ratio = np.array([r[6] / r[7] for r in sel if r[7] > 0])
            print('[demo]   {} {:6s} [{}]: {}/{} agree, ours/reference median {:.3f}, range {:.3f}..{:.3f}'.format(
                metric, name, unit, sum(r[-1] for r in sel), len(sel), np.median(ratio), ratio.min(), ratio.max()))
    for r in table:
        if not r[-1]:
            print('[demo]   differs: {} d=({}, {}) sigma={} {}: ours {:.5f}, reference {:.5f}'.format(
                r[0], r[1], r[2], r[3], r[5], r[6], r[7]))
    return good >= 0.95 * len(table)


def part_a(args):
    ref = {}
    with open(args.paper) as handle:
        for row in csv.DictReader(handle):
            key = (row['metric'], float(row['dxy']), float(row['dt']), float(row['sigma']), row['method'])
            ref[key] = {k: float(row[k]) if row[k] else float('nan') for k in ('q1', 'median', 'q3', 'mean')}
    reading = {'ori': lambda v: v * (10 ** (4 * 0.5 / 298.5) - 1), 'pos': lambda v: 0.0005}
    table, text_ok, times = [], True, []
    print('\n[demo] Part A, five data sets, our run of the test program of the authors (FMT = FSM)')
    print('[demo]  dxy[m] dt[rad] sigma[m]     n  orientation[deg] q1/med/q3/mean (paper)          position[m] med/mean (paper)')
    for disp in DISP:
        for sigma in (0.01, 0.03, 0.05, 0.10, 0.20):
            data = {}
            for metric in ('ori', 'pos'):
                folders = [os.path.join(args.work, 'logs', 'FMT', s, conf(1, 5, disp, sigma)) for s in SETS]
                data[metric] = np.concatenate([load(f, metric) for f in folders])
                rows = compare(data[metric], ref[(metric,) + disp + (sigma, 'FSM')], N_PAPER, reading[metric])
                table += [(metric,) + disp + (sigma, len(data[metric])) + r for r in rows]
            times += [np.loadtxt(os.path.join(f, 'times', 'total_times.txt'), ndmin=1) for f in folders]
            o, p = [r[6:8] for r in table[-8:-4]], [r[6:8] for r in table[-4:]]
            print('[demo]  {:.2f}   {:.3f}   {:.2f}   {:6d}  {} ({})   {:.4f}/{:.4f} ({:.4f}/{:.4f})'.format(
                disp[0], disp[1], sigma, len(data['ori']), '/'.join('{:.3f}'.format(x[0]) for x in o),
                '/'.join('{:.3f}'.format(x[1]) for x in o), p[1][0], p[3][0], p[1][1], p[3][1]))
            if sigma in (0.01, 0.20):
                low, high = (72, 74) if sigma == 0.01 else (33, 36)
                share = 100 * np.mean(data['ori'] < 0.0625)
                tol = 0.5 + Z * np.sqrt(share * (100 - share) / len(data['ori']))
                good = low - tol <= share <= high + tol
                text_ok = text_ok and good
                print('[demo]     below 0.0625 deg: {:.1f} % (paper {}-{} %, tolerance {:.1f}) {}'.format(
                    share, low, high, tol, 'ok' if good else 'DIFFERS'))
    ok = report('A, paper Fig. 4', table, os.path.join(args.csv, 'partA.csv'))
    times = np.concatenate(times)
    print('[demo]   time per match: mean {:.1f} ms, median {:.1f} ms (paper 17.7-23.7 ms at 4 GHz; shared host)'.format(
        1000 * times.mean(), 1000 * np.median(times)))
    return {'A': ok, 'T': text_ok}


def part_b(args):
    table, times = [], [[], []]
    print('\n[demo] Part B, 778 bundled scans, sm_node of this repository against the raw logs of the authors')
    for disp in DISP:
        for sigma in (0.0, 0.01, 0.03, 0.05, 0.10):
            mine = os.path.join(args.work, 'logs', 'FSM', conf(args.reps, 5, disp, sigma))
            theirs = os.path.join(args.authors, 'FMT', 'censi', 'implm6', conf(100, 5, disp, sigma))
            line = '[demo]  {:.2f} {:.3f} {:.2f} '.format(disp[0], disp[1], sigma)
            for metric in ('ori', 'pos'):
                ours, raw = load(mine, metric), load(theirs, metric)
                ref = {n: float(np.percentile(raw, 100 * p)) for n, p in LEVELS}
                ref['mean'] = float(np.mean(raw))
                rows = compare(ours, ref, len(raw), lambda v: 0.0)
                table += [(metric,) + disp + (sigma, len(ours)) + r for r in rows]
                line += ' {} median {:.4f} ({:.4f}) mean {:.4f} ({:.4f})'.format(
                    metric, rows[1][1], rows[1][2], rows[3][1], rows[3][2])
            print(line)
            for k, folder in enumerate((mine, theirs)):
                times[k].append(np.loadtxt(os.path.join(folder, 'times', 'total_times.txt'), ndmin=1).mean())
    print('[demo]   mean time per match: ours {:.1f} ms, authors {:.1f} ms'.format(*[1000 * np.mean(t) for t in times]))
    return {'B': report('B, raw logs of the authors', table, os.path.join(args.csv, 'partB.csv'))}


def part_c(args):
    data = np.vstack([np.loadtxt(os.path.join(args.pairs, f), ndmin=2) for f in sorted(os.listdir(args.pairs))
                      if os.path.getsize(os.path.join(args.pairs, f))])
    same = (data[:, 7] <= 1e-6) & (data[:, 8] <= 1e-6)
    plain = (data[:, 3] == 0) & (data[:, 6] == 0)
    print('\n[demo] Part C, same pairs: {}/{} poses equal ({:.2f} %); without recovery {}/{}'.format(
        same.sum(), len(same), 100 * same.mean(), (same & plain).sum(), plain.sum()))
    print('[demo]   median errors: test program {:.4f} m {:.4f} deg, fsm.h {:.4f} m {:.4f} deg'.format(
        np.median(data[:, 1]), np.degrees(np.median(data[:, 2])), np.median(data[:, 4]), np.degrees(np.median(data[:, 5]))))
    return {'C': same.mean() >= 0.99}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ('work', 'pairs', 'parts', 'paper', 'authors', 'csv'):
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--reps', type=int, required=True)
    args = parser.parse_args()
    checks = {}
    for letter, func in (('A', part_a), ('B', part_b), ('C', part_c)):
        if letter in args.parts:
            checks.update(func(args))
    print('\n[demo] ' + ', '.join('{}: {}'.format(k, 'PASS' if v else 'FAIL') for k, v in sorted(checks.items())))
    print('[demo] RESULT: ' + ('PASS' if all(checks.values()) else 'FAIL'))
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    sys.exit(main())
