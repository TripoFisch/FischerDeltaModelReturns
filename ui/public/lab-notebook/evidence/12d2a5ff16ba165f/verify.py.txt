"""Verify the wired solver on the exact inputs, including meteorological support."""
import hashlib
import json
import pickle
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
from fdmr_runner import delta
from fdmr_plugins.dsm2 import operated_quality as oq
from catalog import issue
import boundaries
from extract import locations


def verify(folder, base, db):
    current = folder.name == 'lab48'
    origin = 1795089600 if current else issue(folder.name)
    data = json.loads(((base if current else folder)/oq.INPUT).read_bytes())
    assert data['issue']==origin
    cfg = delta.load(Path("regions/sf-bay-delta"))
    boundaries.ISSUE = origin
    support = {}
    archived=boundaries.Archive(db)
    wx,_=delta.weather(archived,cfg['temperature'],data['start'],len(data['weather']['air_temperature']),
                       origin,use_forecast=False,support=support)
    assert wx == data['weather']
    destination = folder / 'wired'
    destination.mkdir(exist_ok=True)
    oq.write_inputs(destination, data['start'],origin,wx,data['temperature'],data['ssc'],weather_support=support)
    with (folder/'network.pickle').open('rb') as f:
        assert 'Private cache '+hashlib.file_digest(f,'sha256').hexdigest() in (folder/'water.log').read_text()
        f.seek(0)
        g,w,ch,z=pickle.load(f)
    clock = oq.clock_of(g,w)
    times = clock[clock%900==0]
    result = SimpleNamespace(grid=g,water=w,times=times,checks={})
    layers = oq.calculate(cfg,destination/oq.INPUT,origin,result,ch,z)
    report = dict(origin=origin, support=support, checks=result.checks)
    print('inputs', folder.name, support, flush=True)
    thermal = layers['temperature']
    sha = hashlib.sha256(thermal.channels.astype('<f4').tobytes()).hexdigest()
    expected = json.loads((folder/'mixture.json').read_bytes())['A']['digest']
    report['heat_exact'] = sha == expected
    report['heat_sha256'] = sha
    if data.get('ssc'):
        sample = layers['ssc']
        geo = locations(g,cfg,'ssc')
        assert len(sample.samples)==len(geo)
        source,initial,bed=oq.forcing(data,cfg,'ssc',g,clock)
        control=np.full((len(times),len(geo)),initial)
        step=bed.step
        rows=dict(zip(np.searchsorted(clock,times),range(len(times))))

        def check(i,tr,*args):
            step(i,tr,*args)
            if i in rows:
                for j,p in enumerate(geo.values()):
                    x = (np.arange(p['n'])+.5)*g.net.length[p['index']]/p['n']
                    control[rows[i],j] = np.interp(p['meters'],x,tr.channel_conc(p['index']))
        bed.step=check
        original,_=oq.carry('ssc',g,w,times,oq.surface_exchange.sections(ch,z,w),(source,initial,bed),first=1)
        np.testing.assert_array_equal(original.channels,sample.channels)
        np.testing.assert_array_equal(original.pools,sample.pools)
        actual=np.column_stack([s.values for s in sample.samples])
        np.testing.assert_allclose(actual,control,atol=1.e-10,rtol=0.)
        report['ssc'] = dict(samples=actual.size, largest_difference=float(abs(actual-control).max()),
                             mean_unchanged=True,pools_unchanged=True)
    (folder/'wired.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(folder.name,report['heat_exact'],report.get('ssc'),flush=True)


if __name__=='__main__':
    verify(*map(Path,sys.argv[1:]))
