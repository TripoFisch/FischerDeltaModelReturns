"""Cross heat at surface and through drainage. No observations used here."""
from pathlib import Path
import hashlib
import sys
import json
import numpy as np
from forcing import digest, inputs, weather, PIN
from local_cycles import revise
from trace_heat import load, classify, oq, SITES, STEP

HERE = Path(__file__).resolve().parent.parent
U = HERE/'delta_sky_heat_20261230'
MODES = ('base','L','air','drains')


def run(key,work,archive,dest):
    extra = key=='09-18'
    case = load(key,work,archive/'season'/'09-18')
    ref,water,cfg,data,g,w,geom,clock = case
    if extra:
        driver = archive/'sky_extra'/'driver.json'
        driver_sha = json.loads((HERE/'delta_sky_extra_20261230'/'driver.json').read_bytes())['driver_sha256']
        meta = json.loads((U/'transfer.json').read_bytes())['extra']['issues'][key]['meta']
        expected = {m:meta['branches'][m]['digest'] for m in ('base','L')}
        assert ref['runs']['control']['sha256']==expected['base']
    else:
        driver,driver_sha = archive/'sky'/'driver.json',PIN
        meta = json.loads((U/'local.json').read_bytes())['issues'][key]['meta']
        expected = dict(base=meta['thermal']['base']['digest'],L=meta['trial']['L']['digest'])
        assert ref['heat_sha256']==expected['base']
    assert digest(driver)==driver_sha and water==meta['water']
    sky = json.loads(driver.read_bytes())[key]
    full,last = weather(data,sky)
    local,_ = revise(full,data,sky,'L')
    assert last==meta['full_h']*3600 and sky['origin']==meta['issue'] and sky['cycle']==meta['cycle']
    times = clock[clock%STEP==0]
    after = times>sky['origin']
    sites = {v['site']:g.channel_ids.index(v['channel']) for v in cfg['temp_checks']}
    indexes = [sites[s] for s in SITES]
    logs = {k:meta[k] for k in ('issue','water','cycle','full_h')}
    logs.update(driver_sha256=driver_sha,ledger={})
    values = {}
    for m in MODES:
        original,t0,a = inputs(case,data,'base')
        predicted,t1,b = inputs(case,local,'C')
        assert t0==t1
        if m=='base':
            changed = []
            for name,row in predicted.conc.items():
                if not np.array_equal(row,original.conc[name]):
                    assert classify(cfg,name)=='drainage'
                    np.testing.assert_array_equal(row[clock<=sky['origin']],original.conc[name][clock<=sky['origin']])
                    changed.append(name)
            assert changed
            logs['changed_port_count'] = len(changed)
            for name,row in predicted.boundary.items():
                np.testing.assert_array_equal(row,original.boundary[name])
        src = predicted if m in ('L','drains') else original
        heat = b if m in ('L','air') else a
        layer,budget = oq.carry('temperature',g,w,times,geom,(src,t0,heat),first=1)
        sha = hashlib.sha256(layer.channels.astype('<f4').tobytes()).hexdigest()
        if m in expected:
            assert sha==expected[m],(key,m)
        if m=='base':
            warm = layer.channels[~after].copy()
        else:
            np.testing.assert_array_equal(warm,layer.channels[~after])
        assert budget['relative_error']<1.e-7
        logs['ledger'][m] = dict(digest=sha,budget=budget)
        values[m] = layer.channels[after][:,indexes]
        print(key,m,sha[:10],flush=True)
    np.savez(dest/(key+'.npz'),times=times[after],sites=SITES,**values)
    (dest/(key+'.json')).write_text(json.dumps(logs,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    run(sys.argv[1],*map(Path,sys.argv[2:]))
