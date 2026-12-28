"""Paired, within-issue changes and error budgets on the archived Delta panel."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum, isclose, sqrt
from pathlib import Path
from statistics import pstdev
import argparse
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / 'scorecard_20261225'
sys.path.insert(0, str(PREV / 'thirtyfirst'))
import audit

MAIN = ('first', 'late', 'gap', 'evening')
METHODS = ('promoted', 'dsm2')
FULL = '6-119'


def support(rows):
    n = len(rows)
    issues = len({r['issue'] for r in rows})
    return dict(n=n, issues=issues, readings=len({r['reading'] for r in rows}),
                eligible=n >= 24 and issues >= 2)


def errors(predicted, observed):
    assert len(predicted) == len(observed) > 0
    err = [p - o for p, o in zip(predicted, observed)]
    return dict(rms=sqrt(fsum(e * e for e in err) / len(err)),
                mae=fsum(map(abs, err)) / len(err), bias=fsum(err) / len(err))


def partition(rows, err, unique):
    """Resolve mean offsets per trajectory, allowing equal weight per reading."""
    counts = Counter(r['reading'] for r in rows)
    by_issue = defaultdict(list)
    for row, e in zip(rows, err, strict=True):
        w = 1 / counts[row['reading']] if unique else 1
        by_issue[row['issue'], row['published']].append((w, e))
    total = offset = centered = weight = 0.0
    for pairs in by_issue.values():
        mass = fsum(w for w, _ in pairs)
        mean = fsum(w * e for w, e in pairs) / mass
        weight += mass
        total += fsum(w * e**2 for w, e in pairs)
        offset += mass * mean**2
        centered += fsum(w * (e - mean)**2 for w, e in pairs)
    assert isclose(weight, len(counts) if unique else len(rows), rel_tol=1e-10)
    assert isclose(total, offset + centered, rel_tol=1e-10)
    return dict(weight=weight, sse=total, offset_sse=offset, centered_sse=centered,
                share=offset / total if total else None,
                floor=sqrt(centered / weight), rms=sqrt(total / weight))


def level(rows):
    out = support(rows)
    out['last_count'] = sum(r['last'] != '' for r in rows)
    if not rows:
        return out
    obs = [float(r['observed']) for r in rows]
    for key in (*METHODS, 'last'):
        if any(r[key] == '' for r in rows):
            out[key] = None
            continue
        y = [float(r[key]) for r in rows]
        e = [p - o for p, o in zip(y, obs)]
        out[key] = dict(**errors(y, obs), ordinary=partition(rows, e, False),
                        distinct=partition(rows, e, True))
    return out


def pairs(rows, lag):
    by_lead = {}
    for r in rows:
        k = r['start'], r['station'], r['issue'], r['published'], int(r['lead'])
        assert k not in by_lead
        by_lead[k] = r
    for (*trajectory, lead), end in by_lead.items():
        start = by_lead.get((*trajectory, lead - lag))
        if start and int(end['reading']) - int(start['reading']) == 3600 * lag:
            yield start, end



def change(rows, hours):
    exact = list(pairs(rows, hours))
    out = support([b for _, b in exact])
    if not exact:
        return out

    def increments(key):
        return [float(b[key]) - float(a[key]) for a, b in exact]

    obs = increments('observed')
    scale = pstdev(obs)
    out.update(observed_zero=obs.count(0), observed_sd=scale)
    for key in (*METHODS, 'flat'):
        y = increments(key) if key != 'flat' else [0] * len(obs)
        right = sum(p * o > 0 for p, o in zip(y, obs))
        wrong = sum(p * o < 0 for p, o in zip(y, obs))
        still = sum(p == 0 and o != 0 for p, o in zip(y, obs))
        moving = len(obs) - out['observed_zero']
        assert right + wrong + still == moving
        out[key] = dict(**errors(y, obs), right=right, wrong=wrong,
                        flat_miss=still, predicted_zero=y.count(0),
                        agreement=right / moving if moving else None,
                        sd_ratio=pstdev(y) / scale if scale else None,
                        larger=sum(abs(p) > abs(o) for p, o in zip(y, obs)))
    return out


def beat(row, vs, margin=0):
    if not row['eligible'] or not row.get(vs):
        return None
    return row['promoted']['rms'] < (1 - margin) * row[vs]['rms']


def majority(row):
    if not row['eligible']:
        return None
    shares = [row['promoted'][k]['share'] for k in ('ordinary', 'distinct')]
    return None if None in shares else min(shares) > 0.5


def score(by_site, sites, clock, lo, hi):
    scores = {}
    for site in sites:
        rows = [r for r in by_site[site] if lo <= float(r[clock]) < hi]
        levels = level(rows)
        scores[site] = dict(level=levels, offset=majority(levels))
        for lag in (6, 25):
            scores[site][str(lag)] = change(rows, lag)
    return scores


def summary(scores, label):
    out = {}
    for key in ('dsm2', 'last' if label == 'level' else 'flat'):
        compared = {s: v[label] for s, v in scores.items() if beat(v[label], key) is not None}
        out[key] = dict(sites=len(compared),
                        wins=[s for s, r in compared.items() if beat(r, key)],
                        wins5=[s for s, r in compared.items() if beat(r, key, .05)],
                        ties=[s for s, r in compared.items()
                              if r['promoted']['rms'] == r[key]['rms']])
    if label == 'level':
        out['majority'] = [s for s, r in scores.items() if r['offset']]
    else:
        for margin in (0, .05):
            out['both5' if margin else 'both'] = [
                s for s, r in scores.items()
                if beat(r[label], 'flat', margin) and beat(r[label], 'dsm2', margin)]
        for key in ('last', 'dsm2'):
            rival = key if key == 'dsm2' else 'flat'
            out[key + '_switch'] = {
                s: 'change only' if beat(r[label], rival) else 'level only'
                for s, r in scores.items()
                if None not in (beat(r[label], rival), beat(r['level'], key))
                and beat(r[label], rival) != beat(r['level'], key)}
    return out



def calculate(groups):
    sites = sorted({r['station'] for rows in groups.values() for r in rows})
    assert len(sites) == 31
    assert set(groups) == set(MAIN) | {'recent'}
    metrics = {}
    counts = {}
    for group, rows in groups.items():
        by_site = defaultdict(list)
        for r in rows:
            by_site[r['station']].append(r)
        for clock in ('lead', 'elapsed'):
            for lo, hi in audit.BANDS:
                label = f'{clock}/{group}/{lo}-{hi-1}'
                panel = score(by_site, sites, clock, lo, hi)
                metrics[label] = panel
                counts[label] = {k: summary(panel, k) for k in ('level', '6', '25')}
                if lo == 6 and hi == 120 and clock == 'lead':
                    assert sum(r['level']['n'] for r in panel.values()) == audit.GROUPS[group]

    primary = counts['lead/first/6-119']['level']
    assert (len(primary['dsm2']['wins']), len(primary['dsm2']['wins5']),
            len(primary['last']['wins']), primary['last']['sites']) == (30, 18, 7, 24)
    assert sum(len(rows) for rows in groups.values()) == 78448
    stable = {}
    for clock in ('lead', 'elapsed'):
        for key, flag in [('level', 'majority'), ('6', 'both'), ('25', 'both'),
                          ('6', 'both5'), ('25', 'both5')]:
            sets = [set(counts[f'{clock}/{g}/{FULL}'][key][flag]) for g in MAIN]
            stable[f'{clock}/{key}/{flag}'] = sorted(set.intersection(*sets))
    return dict(eligible_rule='24 or more rows or increments in at least two issues',
                groups=audit.GROUPS, units={s: 'PSU' if s in ('FFFC1', 'RYEC1')
                                          else 'µS/cm' for s in sites},
                stable=stable, panels=counts), metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    assert __debug__, 'Assertions required'
    counts, metrics = calculate(audit.read())
    sources = [HERE / 'saltdelta.py', HERE / 'test_saltdelta.py',
               *sorted(p for p in HERE.glob('*-plan.md') if not p.name.startswith('delta-cycle-')), Path(audit.__file__)]
    sources += [PREV / version / name for version in ('thirtieth', 'thirtyfirst')
                for name in ('inventory.json', 'matched.csv.gz')]
    counts['sha256'] = {p.relative_to(HERE.parent).as_posix(): sha256(p.read_bytes()).hexdigest()
                        for p in sources}
    for name, value in (('panels.json', counts), ('stations.json.gz', metrics)):
        data = (json.dumps(value, sort_keys=True, allow_nan=False, indent=2) + '\n').encode()
        if name.endswith('.gz'):
            data = gzip.compress(data, compresslevel=6, mtime=0)
        dest = HERE / name
        if args.check:
            assert dest.read_bytes() == data, name
        else:
            dest.write_bytes(data)
        print(name, len(data), sha256(data).hexdigest())
    print(counts['stable'])


if __name__ == '__main__':
    main()

