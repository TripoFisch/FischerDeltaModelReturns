"""Hold observation windows identical for the two thermal pathways."""
import json
from pathlib import Path
import sqlite3
import sys
from unittest.mock import patch
import numpy as np
from memory import readings
from trace_heat import SITES, KEYS
from switch import MODES, U
from summarize import BANDS, average, WEST, EAST
import pairing


def attribution(data):
    """Calculate the change between model arms, with no residual heat approximation."""
    value = {name:data[name].astype(float) for name in MODES}
    a = value['air']-value['base']
    d = value['drains']-value['base']
    delta = value['L']-value['base']
    interaction = delta-a-d
    a += interaction/2
    d += interaction/2
    np.testing.assert_allclose(a+d,delta,rtol=0.,atol=1e-12)
    assert len(a)>0
    v = dict(air=float(a.mean()),drains=float(d.mean()),joint=float(delta.mean()),
             absolute_air=float(abs(a).mean()),absolute_drains=float(abs(d).mean()),
             interaction=float(abs(interaction).mean()))
    return v


def detail(out,conn,key,meta):
    origin = meta['issue']
    with np.load(out/(key+'.npz')) as f:
        ts = f['times']
        assert list(f['sites'])==list(SITES)
        end = origin+int(meta['supported_h']*3600)
        lead = (ts-origin)/3600
        results = {}
        for label,(lo,hi) in dict(all=(0,336),**BANDS).items():
            by_site = {}
            for i,site in enumerate(SITES):
                obs = readings(conn,site,origin+1,end)
                valid = np.isin(ts,list(obs)) & (lead>lo) & (lead<=hi)
                if len(obs)<48 or not valid.any():
                    continue
                site_values = {n:f[n][valid,i] for n in MODES}
                by_site[site] = dict(n=int(valid.sum()),metrics=attribution(site_values))
            def region(sites):
                return average([by_site[k]['metrics'] for k in sites if k in by_site])
            results[label] = dict(by_site=by_site,west=region(WEST),east=region(EAST),both=region(SITES))
        return results


def compare(out,db):
    with patch.object(pairing,'MODES',MODES),patch.object(pairing,'WINDOWS',KEYS):
        report = pairing.summary(out,db)
    earlier = json.loads((U/'local.json').read_bytes())['issues']
    earlier.update(json.loads((U/'transfer.json').read_bytes())['extra']['issues'])
    reader = sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    for key,issue in report['issues'].items():
        metrics = issue['metrics']
        a = issue['paths'] = detail(out,reader,key,issue['meta'])
        for label,original in earlier[key]['metrics'].items():
            assert original.keys()==metrics[label].keys()
            for site,row in original.items():
                for m in ('base','L','hold'):
                    assert row.get(m)==metrics[label][site].get(m)
        for site,info in a['all']['by_site'].items():
            assert info['n']==metrics['all'][site]['base']['n']
    reader.close()
    def vote(first,other):
        return sum(all(row['paths']['all'][zone][first]>row['paths']['all'][zone][other]
                       for zone in ('west','east')) for row in report['issues'].values())
    report['summary'] = {name:{zone:average([row['paths'][name][zone] for row in report['issues'].values()])
                              for zone in ('west','east','both')} for name in ('all',*BANDS)}
    report['paired_dominance'] = dict(air=vote('absolute_air','absolute_drains'),
                                      drains=vote('absolute_drains','absolute_air'))
    return report


if __name__=='__main__':
    print(json.dumps(compare(*map(Path,sys.argv[1:])),indent=2,allow_nan=False))
