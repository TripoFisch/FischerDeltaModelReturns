"""Keep bed, moving water and an explicit point-in-time heat increment in one integration."""
import json
from pathlib import Path
import sqlite3
import sys
from unittest.mock import patch

import numpy as np
from column import Coupled
from forcing import PIN, digest, inputs, weather
from fdmr_plugins.dsm2 import operated_quality as oq
from memory import ARCHIVE, RHO_CP, SITES, donor, read_case, readings
from network import connections, adjust, anchors_for
import pairing

MODES = ('base', 'A', 'bed', 'E', 'D', 'mixed')


class Analysis:
    def __init__(self, bed, case, sites, samples, mode):
        self.bed = bed
        self.sites = sites
        self.samples = samples
        self.mode = mode
        self.clock = case[-1]
        self.issue = case[3]['issue']
        self.at = int(np.searchsorted(self.clock, self.issue))
        self.connections = connections(case[4].net, case[5], self.at)
        self.start = self.at - 25*12
        self.history = np.full((101,len(sites)), np.nan, dtype=np.float32)
        self.heat = 0.
        self.info = {}

    def step(self, i, tr, geometry, flow, dt):
        self.bed.step(i,tr,geometry,flow,dt)
        if i < self.start or i > self.at or self.clock[i] % 900:
            return
        held = np.bincount(tr.net.channel_of, tr.v)
        avg = np.bincount(tr.net.channel_of, tr.v * tr.c)/held
        self.history[(i-self.start)//3] = avg[list(self.sites.values())]
        if i != self.at:
            return
        assert np.isfinite(self.history).all()
        evidence = {s:donor(self.samples[s],self.issue,self.history[:,j])
                    for j,s in enumerate(self.sites)}
        anchors = anchors_for(self.sites, evidence, ())
        self.info['donors'] = evidence
        if self.mode == 'bed':
            return
        updated, receipt = adjust(tr.net,tr,self.connections,anchors,self.mode)
        self.info['increment'] = receipt
        if updated is not None:
            tr.c[:] = updated.c
            tr.cp[:] = updated.cp
            self.heat = receipt['adjustment_J']

    @property
    def transferred(self):
        return self.bed.transferred + self.heat / RHO_CP

    def budget(self):
        return dict(**self.bed.budget(), initialization_J=self.heat)


def simulate(key, work, driver, database, dest):
    assert digest(driver) == PIN and digest(database) == ARCHIVE
    sky = json.loads(driver.read_bytes())[key]
    case = read_case(work,key)
    _, _, cfg, original, g, w, geom, clock = case
    packet, horizon = weather(original,sky)
    origin = packet['issue']
    sites = {q['site']:g.channel_ids.index(q['channel']) for q in cfg['temp_checks']}
    reader = sqlite3.connect(database.resolve().as_uri()+'?mode=ro&immutable=1', uri=True)
    samples = {s:readings(reader,s,origin-25*3600,origin) for s in sites}
    reader.close()
    times = clock[clock%900==0]
    after = times>origin
    columns = [sites[s] for s in SITES]
    report = dict(issue=origin,full_h=horizon/3600,cycle=sky['cycle'],runs={})
    values = {}
    for name in MODES:
        if name in ('base','A'):
            continue
        branch = 'C' if name=='mixed' else 'A'
        src, temp, air = inputs(case,packet,branch)
        bed = Coupled(air,g,geom,clock,origin,temp,'A')
        model = Analysis(bed,case,sites,samples,'E' if name=='mixed' else name)
        layer, budget = oq.carry('temperature',g,w,times,geom,(src,temp,model),first=1)
        energy = budget['unaccounted']*RHO_CP + budget['bed_change_J'] - budget['exchanged_J']
        scale = (abs(budget['mass_start']) + abs(budget['in'])) * RHO_CP + abs(budget['air_J'])
        budget['combined_relative'] = abs(energy) / scale
        assert budget['combined_relative'] < 1.e-7
        assert model.info['donors']
        if name == 'bed':
            before = layer.channels[times<origin].copy()
        else:
            np.testing.assert_array_equal(before,layer.channels[times<origin])
            assert model.info['donors'] == report['runs']['bed']['donors']
        values[name] = layer.channels[after][:,columns]
        report['runs'][name] = dict(budget=budget,**model.info)
        print(key,name,budget['combined_relative'],flush=True)
    np.savez(dest/(key+'.npz'),times=times[after],sites=SITES,**values)
    (dest/(key+'.json')).write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')


def verify(dest,control,db):
    merged = dest / 'paired'
    merged.mkdir(exist_ok=True)
    for key in pairing.WINDOWS:
        old = json.loads((control/(key+'.json')).read_bytes())
        new = json.loads((dest/(key+'.json')).read_bytes())
        for label in ('issue','full_h','cycle'):
            assert old[label] == new[label]
        with np.load(control/(key+'.npz')) as a, np.load(dest/(key+'.npz')) as b:
            np.testing.assert_array_equal(a['times'],b['times'])
            np.testing.assert_array_equal(a['sites'],b['sites'])
            np.savez(merged/(key+'.npz'),base=a['base'],A=a['A'],**b)
        (merged/(key+'.json')).write_text(json.dumps(new))
    with patch.object(pairing,'MODES',MODES):
        result = pairing.summary(merged,db)
    for reference in ('base','A'):
        lead = result['lead']
        dates = lead['all']['starts']
        gain = [v[reference]-v['E'] for v in dates.values()]
        m = max(v['E']/v[reference] for v in result['stations'].values())
        n = max(v['equal']['E']/v['equal'][reference] for v in lead.values())
        stable = all(sum(gain)>change for change in gain)
        wins = sum(value>0 for value in gain)
        result['checks']['E_vs_'+reference] = dict(wins=wins, stable=stable, worst_site=m,
            worst_lead=n, passed=sum(gain)>0 and wins>=4 and stable and max(m,n)<=1.05)
    return result


if __name__ == '__main__':
    if sys.argv[1]=='verify':
        print(json.dumps(verify(*map(Path,sys.argv[2:])),indent=2,allow_nan=False))
    else:
        simulate(sys.argv[1],*map(Path,sys.argv[2:]))
