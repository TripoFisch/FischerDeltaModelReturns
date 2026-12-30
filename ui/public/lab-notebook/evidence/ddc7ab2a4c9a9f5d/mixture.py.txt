"""Combine competing heat fluxes at a shared water temperature in missing-weather trials."""
import copy
import hashlib
import json
from pathlib import Path
import pickle
import sqlite3
import sys

import numpy as np
from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_plugins.river_routing import heat
from fdmr_runner import delta
from transfer import measurements, locations, daily_cycle, stats


def mixed_step(original, other, pressure, clock, issue, mode):
    def step(i, tr, geometry, flow, dt):
        if clock[i] <= issue:
            return old(i,tr,geometry,flow,dt)
        area = geometry.surface[i,tr.net.channel_of]/tr.net.n[tr.net.channel_of]
        rate = np.divide(area, tr.v*heat.RHO_CP, out=np.zeros_like(area),where=tr.v>0)
        n = max(1,int(np.ceil(rate.max()*dt*100)))
        if n>1000:
            raise ValueError("unresolved shallow exchange")
        for _ in range(n):
            tw = tr.c
            control = heat.net_flux(tw,original.air[i],original.dew[i],original.wind[i],original.sun[i],original.cloud[i])
            alt = original if mode=='C' else other
            ta,td,w,rs,c = alt.air[i],alt.dew[i],alt.wind[i],alt.sun[i],alt.cloud[i]
            if mode == 'B':
                second = heat.net_flux(tw, ta, td, w, rs, c)
            else:
                ea = heat.vapour_mmhg(td)
                sky = (heat.SIGMA*(ta+273.15)**4*(heat.BRUNT_A+heat.BRUNT_B*np.sqrt(max(0,ea)))
                       *(1-heat.LONGWAVE_REFLECTED)*(1+heat.CLOUD_LONGWAVE*np.clip(c,0,1)**2))
                back = heat.EMISSIVITY*heat.SIGMA*(tw+273.15)**4
                p = pressure[i]
                def q(e):
                    v = 133.322368*e
                    return .622*v/(p-.378*v)
                rho = p/(287.05*(ta+273.15)*(1+.608*q(ea)))
                sensible = .0014*1005.*(tw-ta)
                latent = .001*(2.501e6-2370.*tw)*(q(heat.vapour_mmhg(tw))-q(ea))
                second = (1-heat.ALBEDO)*rs+sky-back-rho*w*(sensible+latent)
            delta = .5*(control+second)*rate*(dt/n)
            original.transferred += float(delta@tr.v)
            tr.c += delta
    old = original.step
    return step


def run(folder, base, dbfile):
    current = folder.name == 'lab48'
    packet = ((base if current else folder)/oq.INPUT).read_bytes()
    expected = (json.loads(Path("tools/validation/delta_heat_mud_20261230/results.json").read_bytes())['inputs']['input_sha256']
                if current else json.loads((folder/'receipt.json').read_bytes())['sha256'])
    assert hashlib.sha256(packet).hexdigest()==expected
    with (folder/'network.pickle').open('rb') as f:
        assert 'Private cache '+hashlib.file_digest(f,'sha256').hexdigest() in (folder/'water.log').read_text()
        f.seek(0)
        g,w,ch,z=pickle.load(f)
    data=json.loads(packet)
    origin=data['issue']
    with dbfile.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()=='5fe13ba5f3590d169d702021c0195232bdf259c5934d1cb12b9cd2489c0c11da'
    db=sqlite3.connect(dbfile.as_uri()+'?mode=ro&immutable=1',uri=True)
    cfg=delta.load(Path('regions/sf-bay-delta'))
    clock=oq.clock_of(g,w)
    times=clock[clock%900==0]
    geom=oq.surface_exchange.sections(ch,z,w)
    targets=measurements(db,cfg['temp_checks'],'temperature',origin,times)
    spots=locations(g,cfg,'temperature')
    keep={s:q for s,q in targets.items() if len(q[1])>=48}
    assert len(keep)>=3
    other=copy.deepcopy(data)
    daily_cycle(other)
    alt = oq.forcing(other,cfg,'temperature',g,clock)[2]
    result={}
    for mode in ('A','B','C'):
        src,initial,primary=oq.forcing(data,cfg,'temperature',g,clock)
        p = (data if mode=='C' else other)['weather']['air_pressure']
        pressure=100.*np.interp(clock, data['start'] + data['step']*np.arange(len(p)), p)
        assert pressure.min()>70000 and pressure.max()<110000
        primary.step = mixed_step(primary,alt,pressure,clock,origin,mode)
        layer,budget=oq.carry('temperature',g,w,times,geom,(src,initial,primary),first=1)
        scores={}
        for s,(prior,matches) in keep.items():
            v=layer.channels[:,spots[s]['index']]
            scores[s]=stats(np.array(list(matches.values())),v[list(matches)])
        equal=float(np.mean([v['rmse'] for v in scores.values()]))
        result[mode]=dict(budget=budget,stations=scores,equal=equal,
                          digest=hashlib.sha256(layer.channels.astype('<f4').tobytes()).hexdigest())
        print(folder.name,mode,equal,flush=True)
        (folder/'mixture.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    db.close()


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
