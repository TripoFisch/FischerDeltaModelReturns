"""Confirmation replays. These cases have retrospective river and tidal forcing."""
import hashlib
import json
import pickle
from pathlib import Path
import sqlite3
import sys

import numpy as np

from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_plugins.river_routing import heat
from fdmr_plugins.turbidity import ssc_from_turbidity
from fdmr_runner import delta

from catalog import issue
from compare import stats
from extract import locations
from trials import daily_cycle, bulk


def measurements(db, specs, field, origin, times):
    units = {'water_temperature':'degC', 'turbidity_ntu':'NTU', 'turbidity_fnu':'FNU'}
    records = {}
    for st in specs:
        name, parameter = st['site'], st['parameter']
        sql = """SELECT o.t, o.value, o.qualifier, s.unit
                 FROM obs o JOIN series s ON s.id=o.series_id
                 WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t BETWEEN ? AND ? ORDER BY o.t"""
        matched, prior = {}, None
        for t,v,q,u in db.execute(sql,(st['source'], name, parameter, origin-25*3600, int(times[-1]))):
            if u != units[parameter]:
                raise ValueError(name+' wrong unit')
            if v is None or not np.isfinite(v) or t%900:
                continue
            if field == 'ssc':
                if not 0 <= v <= 4000:
                    continue
                r = st['relation']
                v = ssc_from_turbidity(v, r['a'], r['b'])
            elif q or not -2 <= v <= 45:
                continue
            if t <= origin:
                prior = v
            else:
                i = np.searchsorted(times, t)
                assert times[i] == t and i not in matched
                matched[int(i)] = v
        records[name] = (prior, matched)
    return records


def simulate(cfg, g, w, geometry, clock, times, data, field, mode, points):
    flux = heat.net_flux
    if mode.endswith('cycle'):
        old = {k:np.asarray(v) for k,v in data['weather'].items()}
        daily_cycle(data)
        if mode == 'damped-cycle':
            i = (data['issue'] - data['start'])//data['step']
            for k, a in data['weather'].items():
                anomaly = old[k][i+1] - float(a[i+1:i+97].mean())
                a[i+1:i+97] += anomaly*(1.-np.arange(96)/96.)
                if k in ('wind_speed','cloud_cover'):
                    np.clip(a,0.,1. if k=='cloud_cover' else None,out=a)
    src, init, surface = oq.forcing(data, cfg, field, g, clock)
    if mode == 'lake-cycle':
        bulk(surface,data,clock,.0014,.001)
    if mode == 'neutral-cycle':
        bulk(surface,data,clock,.0011,.0011)
    found = {}
    if field == 'ssc':
        found = {s: np.full(times.shape, init) for s in points}
        step = surface.step
        rows = dict(zip(np.searchsorted(clock, times), range(len(times))))

        def watch(i, tr, *args):
            step(i, tr, *args)
            if i in rows:
                for s,p in points.items():
                    a,b = tr.c[p['left']],tr.c[p['right']]
                    found[s][rows[i]] = a+(b-a)*p['fraction']
        surface.step = watch
    try:
        layer, budget = oq.carry(field,g,w,times,geometry,(src,init,surface),first=1)
    finally:
        heat.net_flux = flux
    return {s:layer.channels[:,v['index']] for s,v in points.items()}, found, budget


def transfer(work, dbfile):
    origin = issue(work.name)
    forcing = (work/oq.INPUT).read_bytes()
    receipt = json.loads((work/'receipt.json').read_bytes())
    assert receipt['issue'] == origin and receipt['latest'] <= origin
    assert hashlib.sha256(forcing).hexdigest()==receipt['sha256']
    # Use only the caller's newly built local cache.
    with (work/'network.pickle').open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
        assert 'Private cache '+digest in (work/'water.log').read_text()
        f.seek(0)
        g,w,ch,z=pickle.load(f)
    with dbfile.open('rb') as stream:
        obs = hashlib.file_digest(stream,'sha256').hexdigest()
    assert obs == '5fe13ba5f3590d169d702021c0195232bdf259c5934d1cb12b9cd2489c0c11da'
    db=sqlite3.connect(dbfile.as_uri()+'?mode=ro&immutable=1',uri=True)
    cfg=delta.load(Path('regions/sf-bay-delta'))
    clock=oq.clock_of(g,w)
    times=clock[clock%900==0]
    assert times[0]==origin-7*86400 and times[-1]==origin+14*86400
    geom=oq.surface_exchange.sections(ch,z,w)
    out={'receipt':receipt,'water':digest,'observations':obs}
    for field,checks in [('temperature','temp_checks'),('ssc','sediment_checks')]:
        if not json.loads(forcing)[field]:
            out[field]={'reason':'Missing source','eligible':False}
            continue
        targets=measurements(db,cfg[checks],field,origin,times)
        spots=locations(g,cfg,field)
        keep={s:q for s,q in targets.items() if len(q[1])>=48}
        result=out[field]=dict(counts={s:len(q[1]) for s,q in targets.items()}, eligible=len(keep)>=3,
                               scores={}, budgets={})
        if not result['eligible']:
            continue
        def evaluate(key,site_fields):
            scores={}
            for s,(prior,matched) in keep.items():
                if s in site_fields:
                    vec = site_fields[s]
                    scores[s]=stats(np.array(list(matched.values())),vec[list(matched)])
            if scores:
                result['scores'][key]=dict(stations=scores,
                                  equal=float(np.mean([v['rmse'] for v in scores.values()])))
        evaluate('hold',{s:np.full(times.shape,v[0]) for s,v in keep.items() if v[0] is not None})
        modes=['mean','cycle','neutral-cycle','lake-cycle','damped-cycle'] if field=='temperature' else ['mean']
        for mode in modes:
            means,linear,check=simulate(cfg,g,w,geom,clock,times,json.loads(forcing),field,mode,spots)
            evaluate(mode,means)
            if linear:
                evaluate('linear',linear)
            result['budgets'][mode]=check
            print(work.name,field,mode,result['scores'][mode]['equal'],flush=True)
            (work/'partial.json').write_text(json.dumps(out,indent=2,allow_nan=False))
    db.close()
    (work/'transfer.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    transfer(Path(sys.argv[1]),Path(sys.argv[2]))
