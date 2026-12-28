"""Compare complete 25-hour cycles within the published development replays."""
from collections import Counter, defaultdict
from math import floor, fsum, isclose, sqrt
from pathlib import Path
from hashlib import sha256
import argparse
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import saltdelta as sd


def cycles(rows, clock):
    by_issue = defaultdict(dict)
    for r in rows:
        hour = floor(float(r[clock]))
        if 6 <= hour < 106:
            k = r['station'], r['issue'], r['published'], r['start']
            assert hour not in by_issue[k]
            by_issue[k][hour] = r

    def complete(index, lo):
        group = [index.get(h) for h in range(lo, lo + 25)]
        if all(group) and all(int(x['reading']) - int(group[0]['reading']) == i * 3600
                              for i, x in enumerate(group)):
            return group

    for key, index in by_issue.items():
        first = complete(index, 6)
        if first:
            for lag in (25, 50, 75):
                after = complete(index, 6 + lag)
                if after and int(after[0]['reading']) - int(first[0]['reading']) == 3600 * lag:
                    yield lag, first, after


def values(rows, key):
    return [float(x[key]) for x in rows]


def diffs(a, b):
    return [later - earlier for earlier, later in zip(a, b, strict=True)]


def parts(pairs, key, unique=False):
    counts = Counter(b[0]['reading'] for a, b in pairs)
    weight = total = mean_term = shape = signed = observed = 0.0
    for a, b in pairs:
        d = diffs(values(a, 'observed'), values(b, 'observed'))
        y = diffs(values(a, key), values(b, key)) if key != 'flat' else [0] * 25
        e = diffs(d, y)
        w = 1 / counts[b[0]['reading']] if unique else 1
        bias = fsum(e) / 25
        total += w * fsum(err**2 for err in e)
        mean_term += w * 25 * bias**2
        shape += w * fsum((err - bias)**2 for err in e)
        observed += w * fsum(d)
        signed += w * fsum(e)
        weight += 25 * w
    assert isclose(total, mean_term + shape, rel_tol=1e-10)
    return dict(weight=weight, observed=observed / weight,
                predicted=(signed + observed) / weight, bias=signed / weight,
                rms=sqrt(total / weight), mean_rms=sqrt(mean_term / weight),
                shape_rms=sqrt(shape / weight), mean_sse=mean_term, shape_sse=shape,
                share=mean_term / total if total else None)


def report(pairs):
    starts = len({a[0]['issue'] for a, b in pairs})
    count = len(pairs)
    result = dict(issues=starts, cycles=count, n=count * 25, eligible=starts >= 2,
                  unique_cycles=len({b[0]['reading'] for a, b in pairs}))
    if not count:
        return result
    result['change'] = {k: {label: parts(pairs, k, unique)
                            for label, unique in [('all', False), ('distinct', True)]}
                        for k in ('promoted', 'dsm2', 'flat')}
    repeats = []
    retained = []
    rows = []
    for a, b in pairs:
        first = values(a, 'promoted')
        later = values(b, 'promoted')
        repeats.extend(first)
        shift = (fsum(first) - fsum(later)) / 25
        retained.extend([x + shift for x in later])
        rows.extend(b)
    models = dict(repeat=repeats, fixed=retained, promoted=values(rows, 'promoted'),
                  dsm2=values(rows, 'dsm2'))
    if all(r['last'] != '' for r in rows):
        models['last'] = values(rows, 'last')
    result['last_count'] = sum(r['last'] != '' for r in rows)
    result['level'] = {k: dict(**sd.errors(pred, values(rows, 'observed')),
                               nonpositive=sum(x <= 0 for x in pred))
                       for k, pred in models.items()}
    return result



def rollup(panel):
    summary = dict(sites=0, hours=sum(x['n'] for x in panel.values()),
                   mean=[], shape=[], repeat={}, fixed={})
    for name in ('repeat', 'fixed'):
        summary[name] = {v: [] for v in ('win', 'win5', 'tie', 'loss', 'nonpositive')}
    for site, row in panel.items():
        if not row['eligible']:
            continue
        summary['sites'] += 1
        shares = [v['share'] for v in row['change']['promoted'].values()]
        if None not in shares:
            if min(shares) > .5:
                summary['mean'].append(site)
            if max(shares) < .5:
                summary['shape'].append(site)
        baseline = row['level']['promoted']['rms']
        for name in ('repeat', 'fixed'):
            x = row['level'][name]
            if x['nonpositive']:
                summary[name]['nonpositive'].append(site)
            label = 'win' if x['rms'] < baseline else 'loss' if x['rms'] > baseline else 'tie'
            summary[name][label].append(site)
            if x['rms'] < .95 * baseline:
                summary[name]['win5'].append(site)
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    assert __debug__
    meta = json.loads((HERE / 'panels.json').read_bytes())
    for name, digest in meta['sha256'].items():
        assert sha256((HERE.parent / name).read_bytes()).hexdigest() == digest
    groups = sd.audit.read()
    scores = {}
    counts = {}
    for clock in ('lead', 'elapsed'):
        for g, rows in groups.items():
            lookup = defaultdict(list)
            for step, a, b in cycles(rows, clock):
                for by in (str(step), 'pooled'):
                    lookup[by, a[0]['station']].append((a, b))
            for step in ('25', '50', '75', 'pooled'):
                k = f'{clock}/{g}/{step}'
                scores[k] = {site: report(lookup[step, site]) for site in meta['units']}
                counts[k] = rollup(scores[k])
    stable = {}
    for clock in ('lead', 'elapsed'):
        window = [counts[f'{clock}/{g}/pooled'] for g in sd.MAIN]
        for flag in ('mean', 'shape', 'repeat', 'fixed'):
            def selected(w):
                return set(w[flag]['win5']) if flag in ('repeat', 'fixed') else set(w[flag])
            stable[f'{clock}/{flag}'] = sorted(set.intersection(*map(selected, window)))
    for flag in ('mean', 'shape', 'repeat', 'fixed'):
        stable[flag] = sorted(set(stable['lead/' + flag]) & set(stable['elapsed/' + flag]))
    sources = [HERE / x for x in ('saltcycles.py', 'test_saltcycles.py', 'panels.json')]
    sources.extend(sorted(HERE.glob('delta-cycle-*-plan.md')))
    sha = {p.name: sha256(p.read_bytes()).hexdigest() for p in sources}
    data = dict(scores=scores, counts=counts, stable=stable, sha256=sha, units=meta['units'])
    raw = (json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    packed = gzip.compress(raw, compresslevel=6, mtime=0)
    path = HERE / 'cycles.json.gz'
    if args.check:
        assert path.read_bytes() == packed
    else:
        path.write_bytes(packed)
    print('sha256', sha256(packed).hexdigest(), len(packed), 'bytes')
    print(stable)


if __name__ == '__main__':
    main()

