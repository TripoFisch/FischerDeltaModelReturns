"""Independent arithmetic check of retained arrays, without importing scoring code."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import numpy as np

def audit(folder):
    names=['free','once_initialized','native_cadence','persistence','previous_24h_repeat','preceding_25h_mean']
    # NpzFile member access decompresses that member. Keep each required array
    # once so the independent scalar loops below perform no repeated ZIP reads.
    with np.load(folder/'retrospective.npz') as archive:
        data={name:archive[name] for name in ['times','observed','station_sites',*names]}
    with np.load(folder/'support.npz') as archive:
        support=archive['common']
    result=json.loads((folder/'scores.json').read_text());receipt=json.loads((folder/'retrospective-receipt.json').read_text())
    times=data['times'];obs=data['observed'];sites=data['station_sites'].tolist();origin=receipt['origin'];end=receipt['end']
    checks=0
    def close(actual,expected):
        nonlocal checks
        checks+=1
        if not math.isclose(actual,expected,rel_tol=1e-11,abs_tol=1e-9):raise AssertionError((actual,expected))
    mask=np.isfinite(obs)&(obs>=0)&(times[:,None]>origin)&(times[:,None]<=end)
    for name in names:mask&=np.isfinite(data[name])&(data[name]>=0)
    assert np.array_equal(mask,support)
    assert hashlib.sha256(mask.astype('u1').tobytes()).hexdigest()==result['common_mask_sha256']
    raw=json.loads((folder/'observation-rows.json').read_text())
    for j,site in enumerate(sites):
        past={r[0]:r[1] for r in raw[site] if r[0]<=origin-1800 and r[1] is not None and math.isfinite(r[1]) and 0<=r[1]<=60000 and not str(r[2] or '').strip()}
        last=max(past,default=None)
        mean=[v for t,v in past.items() if origin-90000<t<=origin]
        for i,t in enumerate(times):
            phase=origin-86400+((int(t)-origin-1)%86400)+1
            expected={'persistence':past[last] if last is not None and origin-last<=3600 else None,'previous_24h_repeat':past.get(phase),'preceding_25h_mean':math.fsum(mean)/len(mean) if len(mean)>=50 else None}
            for name,value in expected.items():
                if value is None:assert np.isnan(data[name][i,j]);checks+=1
                else:close(data[name][i,j],value)
    harm_rows=[]
    for row in result['panels']:
        group=row['group'];lead=row['lead']
        js=list(range(len(sites))) if group=='all' else [j for j,s in enumerate(sites) if (s in ('PCT','CSE','EMM') if group=='western' else s not in ('PCT','CSE','EMM'))] if group in ('western','interior') else [sites.index(group.split(':',1)[1])]
        bounds=(0,14) if lead=='all' else (0,3) if lead=='days1-3' else (3,7) if lead=='days4-7' else (7,14) if lead=='days8-14' else (int(lead.split(':')[1])-1,int(lead.split(':')[1]))
        cells=[(i,j) for i,t in enumerate(times) for j in js if origin+bounds[0]*86400<t<=origin+bounds[1]*86400 and mask[i,j]]
        assert len(cells)==row['pairs'];checks+=1
        for name,s in row['scores'].items():
            errors=[float(data[name][i,j]-obs[i,j]) for i,j in cells];n=len(errors)
            close(s['mae'],math.fsum(abs(e) for e in errors)/n);close(s['bias'],math.fsum(errors)/n);close(s['rmse'],math.sqrt(math.fsum(e*e for e in errors)/n))
        for name,s in row['scores'].items():
            for control in ('persistence','previous_24h_repeat','preceding_25h_mean','free'):
                if control!=name and control in row['scores'] and s['mae']>row['scores'][control]['mae']:
                    harm_rows.append((group,lead,name,control))
    assert harm_rows==[(r['group'],r['lead'],r['branch'],r['control']) for r in result['harms']]
    for row in result['daily_means']:
        j=sites.index(row['site']);d=row['day'];ix=[i for i,t in enumerate(times) if origin+(d-1)*86400<t<=origin+d*86400 and mask[i,j]]
        assert len(ix)>=48 and len(ix)==row['n'];checks+=1
        observed=math.fsum(float(obs[i,j]) for i in ix)/len(ix);close(row['observed'],observed)
        for name,value in row['absolute_error'].items():close(value,abs(math.fsum(float(data[name][i,j]) for i in ix)/len(ix)-observed))
    assert receipt['branches']['free']['origin_state_sha256']==receipt['branches']['native_cadence']['origin_state_sha256']
    for name,b in receipt['branches'].items():
        c=b['check'];scale=max(1,abs(c['mass_start'])+abs(c['in'])+abs(c['out'])+abs(c.get('assimilated',0)))
        close(b['normalized_residual'],abs(c['unaccounted'])/scale)
        assert b['normalized_residual']<=1e-6
        if name=='once_initialized':
            assert len(b['analysis'])==1
            close(sum(r['salt_added'] for r in b['analysis']),b['analysis_window_check']['assimilated'])
    return {'status':'pass','scalar_checks':checks,'shared_pairs':int(mask.sum()),'station_days':len(result['daily_means']),'harms_reproduced':len(harm_rows),'source':str(Path(__file__)),'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'scope':'Independent scalar arithmetic and baseline reconstruction; imports no producer metrics. Physical closure inherited from retained solver counters, not independent measured salt-budget closure.'}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--check','--no-write',action='store_true',help='Read-only audit (the default); never alter retained receipts.')
    mode.add_argument('--receipt',type=Path,help='Write a new receipt at this explicit path; existing files are never overwritten.')
    a=p.parse_args(argv)
    if a.receipt is not None and a.receipt.exists():
        p.error('receipt path already exists; retained receipts are immutable')
    result=audit(a.folder)
    if a.receipt is not None:
        with a.receipt.open('x',encoding='utf-8') as stream:
            stream.write(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))
    return result

if __name__=='__main__':main()
