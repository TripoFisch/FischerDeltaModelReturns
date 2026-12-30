"""Compare water present at issue with thermal memory in identical dynamic flows."""
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np
from memory import oq, RHO_CP, STEP, SITES, read_case
from replay import september

KEYS = ('08-19','09-03','09-18','10-03','10-18','11-02','11-19')
TAGS = ('initial','marine','drainage','other')
MODES = ('control','plus','minus')


def load(key,work,extra):
    assert key in KEYS
    return september(extra) if key=='09-18' else read_case(work,key)


class Pulse:
    """Track imposed heat separately from heat flux."""
    def __init__(self, air, index, amount):
        self.air = air
        self.index = index
        self.amount = amount
        self.increment = None

    def step(self, i, tr, sections, flow, dt):
        self.air.step(i,tr,sections,flow,dt)
        if i==self.index:
            assert self.increment is None
            before = tr.mass()
            volume = tr.v.sum()+tr.vp.sum()+sum(v.sum() for v in tr.vb)
            for c in [tr.c,tr.cp,*tr.cb]:
                c[:] += self.amount
            self.increment = float(tr.mass()-before)
            np.testing.assert_allclose(self.increment,self.amount*volume,rtol=1.e-11)

    @property
    def transferred(self):
        return self.air.transferred+self.increment

    def budget(self):
        return dict(self.air.budget(),analysis_J=self.increment*RHO_CP)


def classify(cfg,name):
    groups = cfg['temperature']['inflows']
    if any(re.fullmatch(p,name) for p in groups['sea']):
        return 'marine'
    if any(re.fullmatch(p,name) for p in groups['drainage']):
        return 'drainage'
    return 'other'


def passive(case,mode,at,times,columns):
    _,_,cfg,_,g,w,_,clock = case
    record = np.searchsorted(clock,times)
    assert np.array_equal(clock[record],times) and record[0]>at
    lookup = {j:k for k,j in enumerate(record)}
    one = np.ones(len(clock))
    zero = np.zeros_like(one)
    names = {p:one if mode==classify(cfg,p) else zero for p in g.qext_names}
    boundaries = {n:one if mode=='marine' else zero for n in g.net.boundary_nodes}
    tag = oq.qd.Sources(names,boundaries,list(names))
    y = np.full((len(times),len(g.channel_ids)),np.nan)

    def capture(i,tr,*_):
        if i in lookup:
            volume = np.bincount(g.net.channel_of,tr.v)
            assert np.min(volume)>0.
            y[lookup[i]] = np.bincount(g.net.channel_of,tr.v*tr.c)/volume

    _,_,_,b = oq.qd.run(w,tag,g,at,w.records-1,[],float(mode=='initial'),
                         every=w.records,tally=capture,concentration_unit='fraction')
    balance = {k:float(b[k]) for k in ('mass_start','mass_end','in','out','unaccounted')}
    balance['relative_error'] = abs(balance['unaccounted'])/max(1.,balance['mass_start']+balance['in'])
    assert balance['relative_error']<1e-7 and np.isfinite(y).all()
    return y,dict(balance=balance,min=float(y.min()),max=float(y.max()),
                  inputs=sum(row is one for row in names.values()),
                  station_min=float(y[:,columns].min()),station_max=float(y[:,columns].max()))


def run(key,work,extra,out):
    case = load(key,work,extra)
    ref,cache,cfg,data,g,w,geom,clock = case
    origin = data['issue']
    at = int(np.searchsorted(clock,origin))
    assert clock[at]==origin and g.dt==300
    times = clock[clock%STEP==0]
    after = times>origin
    sites = {q['site']:g.channel_ids.index(q['channel']) for q in cfg['temp_checks']}
    columns = [sites[s] for s in SITES]
    control = ref['runs']['control']['sha256'] if key=='09-18' else ref['heat_sha256']
    output = dict(origin=origin,sites=SITES,water=cache,heat={},supply={})
    rows = {}
    for mode,amount in zip(MODES,(0.,1.,-1.)):
        src,t0,air = oq.forcing(data,cfg,'temperature',g,clock)
        pulse = Pulse(air,at,amount)
        layer,ledger = oq.carry('temperature',g,w,times,geom,(src,t0,pulse),first=1)
        sha = hashlib.sha256(layer.channels.astype('<f4').tobytes()).hexdigest()
        if mode=='control':
            assert sha==control
            before = layer.channels[times<origin].copy()
            reference = layer.channels[times==origin].astype(float)
        else:
            np.testing.assert_array_equal(before,layer.channels[times<origin])
        np.testing.assert_allclose(layer.channels[times==origin],reference+amount,atol=5e-6,rtol=0.)
        output['heat'][mode] = dict(digest=sha,ledger=ledger)
        rows[mode] = layer.channels[after][:,columns].astype(float)
        print(key,mode,ledger['relative_error'],flush=True)
    total = np.zeros((int(after.sum()),len(g.channel_ids)))
    for label in TAGS:
        y,output['supply'][label] = passive(case,label,at,times[after],columns)
        total += y
        rows[label] = y[:,columns]
        print(key,label,output['supply'][label]['balance']['relative_error'],flush=True)
    output['all_channels_partition_max'] = float(np.max(abs(total-1.)))
    output['six_sites_partition_max'] = float(np.max(abs(total[:,columns]-1.)))
    np.savez(out/(key+'.npz'),times=times[after],sites=SITES,**rows)
    (out/(key+'.json')).write_text(json.dumps(output,indent=2,allow_nan=False)+'\n')
    print(key,'finished',flush=True)


if __name__=='__main__':
    run(sys.argv[1],*map(Path,sys.argv[2:]))
