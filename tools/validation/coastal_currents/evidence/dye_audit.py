"""Independent stdlib-only raw mass, time, curve, paired and phase audit."""
from pathlib import Path
import collections
import hashlib
import json
import math
import statistics
import sys

root = Path(sys.argv[1])
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
decl = json.loads((root/'specs-h3/receipt.json').read_text())
score = json.loads((root/'results/replay-scores-h4/results.json').read_text())
curves = json.loads((root/'results/replay-scores-h4/curves.json').read_text())
ledger = ['in_water','canal_in_water','canal_exported','network_to_sea','mesh_to_sea','exported','diverted','lost_at_join','unsupported_at_join']
checks = collections.Counter()
maximum = dict(mass=0., exterior=0., lost=0., unsupported=0., scalar=0.)
raw = {}

def measure(row):
    mass = row['released']; bay, coast = row['meshes']; gate = row['golden_gate']
    outside = bay['in_water']-bay['inside_mouth']+coast['in_water']
    return dict(current_outside_gate=outside/mass, outside_or_exited_model=(outside+row['mesh_to_sea'])/mass,
        ever_exited=gate['ever_exited']/mass, ever_returned=gate['ever_returned']/mass,
        coast_current=coast['in_water']/mass, outer_model_loss=row['mesh_to_sea']/mass,
        coast_entry_gross_mass=coast['released'], coast_return_gross_mass=coast['handed_on'],
        suisun_carquinez_current=gate['now_suisun_carquinez']/mass, suisun_carquinez_ever=gate['ever_suisun_carquinez']/mass,
        san_pablo_current=gate['now_san_pablo']/mass, delta_current=row['networks'][0]['in_water']/mass,
        lost_at_join=row['lost_at_join'], unsupported_at_join=row['unsupported_at_join'],
        diverted=row['diverted']/mass, accounted_mass_error=math.fsum(row[k] for k in ledger)-mass)

def equal(a,b,group):
    assert math.isfinite(a) and math.isfinite(b)
    maximum['scalar'] = max(maximum['scalar'], abs(a-b))
    assert abs(a-b)<1e-12, (a,b,group)
    checks[group] += 1

def stats(values):
    return dict(mean=statistics.fmean(values),min=min(values),max=max(values),
                positive=sum(x>0 for x in values),negative=sum(x<0 for x in values),zero=sum(x==0 for x in values))

for c in decl['cases']:
    assert sha(c['file']) == c['sha256']; checks['spec_hashes'] += 1
    folder = 'reused-controls-h3' if c['branch']=='control' else 'replays-h3'
    path = root/'results'/folder/(c['name']+'.jsonl')
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    assert [r['hours'] for r in rows] == list(range(1,int(c['duration_h'])+1))
    assert c['duration_h'] == (c['end']-c['start'])/3600
    assert c['duration_h'] == 336-c['phase_hour']
    previous = None
    for r in rows:
        assert r['released']==4096
        assert all(math.isfinite(r[k]) and r[k]>=0 for k in ledger)
        maximum['mass'] = max(maximum['mass'], abs(math.fsum(r[k] for k in ledger)-r['released']))
        maximum['exterior'] = max(maximum['exterior'],r['mesh_to_sea'])
        maximum['lost'] = max(maximum['lost'],r['lost_at_join'])
        maximum['unsupported'] = max(maximum['unsupported'],r['unsupported_at_join'])
        g = r['golden_gate']
        assert 0<=g['ever_returned']<=g['ever_exited']<=r['released']
        assert g['return_crossings']<=g['exit_crossings'] and g['ever_exited']<=g['exit_crossings']
        if previous:
            assert all(g[k]>=previous[k] for k in ['ever_exited','ever_returned','exit_crossings','return_crossings'])
        previous=g; checks['hourly_ledgers']+=1
    raw[c['name']] = (rows,sha(path))
lookup = {c['name']:c for c in score['cases']}
assert len(lookup)==len(raw)==192
for name,c in lookup.items():
    rows,digest=raw[name]
    assert digest==c['source_sha256']
    assert curves[name]['hours']==[r['hours'] for r in rows]
    assert c['first_gate_exit_h']==next((r['hours'] for r in rows if r['golden_gate']['ever_exited']>0),None)
    assert c['first_coast_entry_h']==next((r['hours'] for r in rows if r['meshes'][1]['released']>0),None)
    for row,reported in [(rows[int(h)-1],v) for h,v in c['panels'].items()]+list(zip(rows,curves[name]['values'])):
        actual=measure(row)
        for key,value in reported.items(): equal(value,actual[key],'curves_and_panels')
for pair in score['paired']:
    prefix=f"{pair['site']}-{pair['phase_hour']:02}-{pair['mode']}-{pair['seed']}-"
    for hour,panel in pair['difference'].items():
        for key,value in panel.items():
            equal(value,lookup[prefix+pair['branch']]['panels'][hour][key]-lookup[prefix+'control']['panels'][hour][key],'paired_differences')
for site,modes in score['summary'].items():
    for mode,group in modes.items():
        for branch in ['control','E1','raw']:
            selected=[c for c in lookup.values() if c['site']==site and c['mode']==mode and c['branch']==branch]
            for panel,metrics in group[branch].items():
                rows=[c['panels'][str(int(c['duration_h'])) if panel=='tail' else panel] for c in selected]
                assert rows
                for metric,reported in metrics.items():
                    actual=stats([r[metric] for r in rows])
                    for k,v in reported.items(): equal(v,actual[k],'phase_aggregates')
        for branch,panels in group['paired'].items():
            selected=[p for p in score['paired'] if p['site']==site and p['mode']==mode and p['branch']==branch]
            for panel,metrics in panels.items():
                rows=[p['difference'][str(int(p['duration_h'])) if panel=='tail' else panel] for p in selected]
                for metric,reported in metrics.items():
                    actual=stats([r[metric] for r in rows])
                    for k,v in reported.items(): equal(v,actual[k],'paired_phase_aggregates')
assert maximum['mass']==maximum['lost']==maximum['unsupported']==0
assert sha(decl['binary'])==decl['binary_sha256']
tail={s:{m:{b:{k:score['summary'][s][m]['paired'][b]['tail'][k] for k in ['current_outside_gate','ever_returned','suisun_carquinez_ever']} for b in ['E1','raw']} for m in ['advection','diffusive']} for s in score['summary']}
print(json.dumps(dict(passed=True,cases=len(raw),checks=dict(checks),maximum=maximum,
    day7_unchanged_pairs={b:{k:sum(p['difference']['168'][k]==0 for p in score['paired'] if p['branch']==b) for k in ['current_outside_gate','ever_exited','ever_returned']} for b in ['E1','raw']},
    tail_pair_differences=tail, binary_sha256=decl['binary_sha256'],
    sources={str(p):sha(p) for p in [Path(__file__),root/'specs-h3/receipt.json',root/'results/replay-scores-h4/results.json',root/'results/replay-scores-h4/curves.json']},
    scope='Independent raw mass, complete declared phase support, cumulative counts, all curve/panel arithmetic, paired differences and phase aggregates; no scorer imports. Source exterior loss remains separate from supported water outside the physical Gate. Retrospective synthetic dye is not observed spill skill.'),indent=2))
