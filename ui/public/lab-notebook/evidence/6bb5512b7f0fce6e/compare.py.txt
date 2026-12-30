"""Match the two audits without rounding, changing records or pooling quantities."""
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ISSUE = 1795089600
CUTOFF = ISSUE + 7*86400


def stats(observed, estimate):
    diff = np.array(estimate) - observed
    assert np.isfinite(diff).all() and diff.size
    return dict(n=diff.size, bias=float(np.mean(diff)), rmse=float(np.sqrt(np.mean(diff**2))),
                mae=float(np.mean(abs(diff))))


def compare(work, field, modes):
    channel = json.loads((work/'channels.json').read_bytes())
    thermal = field == 'temperature'
    path = work / ('temp/obs.csv' if thermal else 'sed/pairs.csv')
    pairs, held, at = {}, {}, {}
    with np.load(work/(field+'-stations.npz')) as data:
        times, sites = data['times'], data['sites'].tolist()
        predictions = {k:data[k] for k in ('mean', 'cell', 'linear')}
    with path.open() as f:
        for r in csv.DictReader(f):
            site, t = r['site'], int(r['t'])
            if not thermal:
                held[site] = float(r['held'])
            value = float(r['value' if thermal else 'observed'])
            at[site] = channel.index(int(r['channel']))
            if t <= ISSUE:
                if thermal and t >= held.get(site, (-1,))[0]:
                    held[site] = t, value
                continue
            if t > times[-1]:
                continue
            idx = np.searchsorted(times, t)
            assert times[idx] == t and site in sites and idx not in pairs.setdefault(site, {})
            pairs[site][idx] = value
    if thermal:
        held = {s:v[1] for s,v in held.items()}
    for mode in modes:
        with np.load(work/(mode+'.npz')) as data:
            np.testing.assert_array_equal(data['times'], times)
            predictions[mode] = data['channels'][:,[at[s] for s in sites if s in at]]
        assert len(at)==len(sites)
    predictions['hold'] = np.broadcast_to([held[s] for s in sites], predictions['mean'].shape)
    metrics = {}
    for k, mask in [('early',times<=CUTOFF),('late',times>CUTOFF),('all',times>ISSUE)]:
        summary = {}
        for name, p in predictions.items():
            rows, pooled, obs = {}, [], []
            for col, s in enumerate(sites):
                ix = [i for i in pairs[s] if mask[i]]
                if not ix:
                    continue
                truth = np.array([pairs[s][i] for i in ix])
                rows[s] = stats(truth, p[ix,col])
                pooled.extend(p[ix,col])
                obs.extend(truth)
            assert len(rows) >= 3
            summary[name] = dict(equal=float(np.mean([v['rmse'] for v in rows.values()])),
                                 pooled=stats(np.array(obs),pooled), sites=rows)
        metrics[k] = summary
    selection = {}
    for group, keys in [('location',['cell','linear']), ('mechanism',modes)]:
        if not keys:
            continue
        chosen = min(keys, key=lambda k: metrics['early'][k]['equal'])
        relative = {s: float(v['rmse']/metrics['late']['mean']['sites'][s]['rmse'])
                    for s,v in metrics['late'][chosen]['sites'].items()}
        ok = all(metrics[k][chosen]['equal'] < metrics[k]['mean']['equal'] for k in ('early','late'))
        selection[group] = dict(best_first_week=chosen, late_ratios=relative, passes=ok and max(relative.values())<=1.05)
    return dict(input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), issue=ISSUE, last=int(times[-1]),
                metrics=metrics, selection=selection)


if __name__ == '__main__':
    print(json.dumps(compare(Path(sys.argv[1]),sys.argv[2],sys.argv[3:]), indent=2, allow_nan=False))
