"""Independent final-time, matched-input and tracer mass audit (stdlib only)."""
import argparse
import hashlib
import json
import math
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def check_case(spec_path, output_path):
    spec=json.loads(spec_path.read_text());values=rows(output_path)
    expected=float(spec['end']-spec['start'])/3600
    assert values and len(values)==math.ceil(expected),(output_path,len(values),expected)
    maximum=0.
    for i,row in enumerate(values,1):
        assert row['t']==min(spec['start']+i*3600,spec['end'])
        assert row['hours']==(row['t']-spec['start'])/3600
        components=[row[key] for key in ('in_water','canal_in_water','canal_exported','network_to_sea',
            'mesh_to_sea','exported','diverted','lost_at_join','unsupported_at_join')]
        assert all(value>=-1e-9 for value in components)
        residual=max(abs(sum(components)-row['released']),abs(sum(components)-row['accounted']))
        maximum=max(maximum,residual)
        assert residual<1e-7
        assert row['released']==spec['parcels']
    final=values[-1]
    assert final['t']==spec['end'] and final['hours']==expected
    return {'case':output_path.stem,'rows':len(values),'declared_start':spec['start'],'declared_end':spec['end'],
        'expected_hours':expected,'actual_final_hours':final['hours'],'final_lost_at_join':final['lost_at_join'],
        'final_unsupported_at_join':final['unsupported_at_join'],'max_mass_residual':maximum,
        'spec_sha256':sha(spec_path),'result_sha256':sha(output_path)}


def main(root, destination):
    mc=[]
    paths=[root/'specs-mc-f7'/f'{mode}-{phase:02}-{seed}.json' for mode in ('published','raw_uv')
        for phase in (0,6,12,18) for seed in (2027,2028,2029)]
    assert len(paths)==24
    assert {p.stem for p in paths}=={p.stem for p in (root/'results-mc-f7').glob('*.jsonl')}
    for spec in paths:
        item=check_case(spec,root/'results-mc-f7'/(spec.stem+'.jsonl'))
        assert item['final_lost_at_join']==item['final_unsupported_at_join']==0
        if spec.stem.startswith('published-'):assert item['expected_hours']==336
        mc.append(item)
    pairs=[]
    old_paths=[root/'specs-f2'/f'{location}-{phase:02}-{mode}.json' for location in ('chipps','delta')
        for phase in (0,6,12,18) for mode in ('advection_only','published')]
    assert len(old_paths)==16
    for old_spec in old_paths:
        new_spec=root/'specs-fixed-f6'/('fixed-'+old_spec.name)
        before=json.loads(old_spec.read_text());after=json.loads(new_spec.read_text())
        changes={key for key in before.keys()|after.keys() if before.get(key)!=after.get(key)}
        assert changes=={'track_gate'} and after['track_gate'] is True
        a=check_case(old_spec,root/'results-f2'/(old_spec.stem+'.jsonl'))
        b=check_case(new_spec,root/'results-fixed-f6'/('fixed-'+old_spec.stem+'.jsonl'))
        assert a['expected_hours']==b['expected_hours']==336
        assert b['final_lost_at_join']==b['final_unsupported_at_join']==0
        pairs.append({'case':old_spec.stem,'before':a,'after':b,'specification_differences':sorted(changes)})
    before_lost=sum(x['before']['final_lost_at_join'] for x in pairs)
    after_lost=sum(x['after']['final_lost_at_join'] for x in pairs)
    assert before_lost==17 and after_lost==0
    receipt={'passed':True,'independent_auditor_sha256':sha(Path(__file__)),
        'monte_carlo_cases':mc,'paired_fix_cases':pairs,'mc_count':len(mc),'paired_count':len(pairs),
        'before_lost_tracer_units':before_lost,'after_lost_tracer_units':after_lost,
        'published_declared_hours':sorted({x['expected_hours'] for x in mc if x['case'].startswith('published-')}),
        'raw_current_declared_hours':sorted({x['expected_hours'] for x in mc if x['case'].startswith('raw_uv-')}),
        'max_mass_residual':max(x['max_mass_residual'] for x in mc+[y[z] for y in pairs for z in ('before','after')]),
        'scope':'Every saved hourly row and exact declared final time checked; 24 Monte Carlo cases and 16 old/fixed pairs. 4096 unit-mass parcels per simulation. Sum of 17 losses is across independent cases, not a shared physical release. Raw currents have their own shorter declared support and are not claimed 14-day trajectories. Specs match exactly except enabled Gate diagnostics; code/binary provenance is retained separately by the coordinator.',
        'routing_source_sha256':{str(p):sha(p) for p in [root/'routing-baseline.rs',root/'source/crates/fdmr-compute/src/network/routing.rs'] if p.exists()},
        'declaration_sha256':{str(p):sha(p) for p in [root/'specs-mc-f7/plan.json',root/'specs-f2/amendment.json']}}
    destination.write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({key:value for key,value in receipt.items() if key not in ('monte_carlo_cases','paired_fix_cases','routing_source_sha256')},indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path);parser.add_argument('out',type=Path)
    args=parser.parse_args();main(args.root,args.out)
