"""Fixed new coupled parameters plus exposed equal-schedule continuation."""
import argparse
import json
from pathlib import Path
import numpy as np
from run import prior, write


def run(case, scheme, dest):
    dest.mkdir()
    write(dest/'declaration.json', {**case, 'schedule':scheme})
    coupled=prior.make(case)
    coupled.block.set_hydraulic_diagnostic(False, scheme=='equal')
    states=[prior.state(coupled,case['cell_lengths_m'])]
    reports=[]; records=[]; failures=[]
    while coupled.time_s<case['duration_s']:
        t=coupled.time_s
        dt=min(case['dt_s'],case['duration_s']-t)
        before=coupled.state_hash()
        try:
            report=coupled.step(dt,prior.external_amounts(coupled,case,dt),start_s=t)
        except BaseException as error:
            failures.append({'time_s':t,'error':repr(error),'state_before_sha256':before,'state_after_sha256':coupled.state_hash()})
            break
        reports.append(report)
        records.append({'start_s':t,'end_s':coupled.time_s,'iterations':report['iterations'],'substeps':report['substeps'],
                        'guess_retractions':report['guess_retractions'],'safeguards':report['safeguards']})
        states.append(prior.state(coupled,case['cell_lengths_m']))
    arrays={k:np.array([s[k] for s in states]) for k in states[0]}
    for key,shape in {'port_amounts':(2,case['layers'],6),'external_amounts':(2,case['layers'],3),
                      'coupling_residual':(4,),'iterations':(),'substeps':(),'guess_retractions':()}.items():
        arrays[key]=np.asarray([r[key] for r in reports]).reshape(len(reports),*shape)
    np.savez_compressed(dest/'witness.npz',**arrays)
    result={'id':case['id'],'status':'failed' if failures else 'completed','accepted':records,'rejected':failures}
    write(dest/'results.json',result)
    print(json.dumps({'id':case['id'],'scheme':scheme,'status':result['status']}),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('inputs',type=Path);p.add_argument('output',type=Path)
    args=p.parse_args();args.output.mkdir(parents=True,exist_ok=False)
    base=json.loads((args.inputs/'declaration.json').read_text())
    plan=json.loads((Path(__file__).with_name('plan-heldout.json')).read_text())
    for control in plan['coupled_cases']:
        for scheme in control['schemes']:
            case=json.loads(json.dumps(base))
            if control['id']!='exposed_equal_full':
                depth=control['depth_m'];dx=control['dx_m']
                case['geometry']['depth_m']=depth
                case['cell_lengths_m']=[dx]*round(case['geometry']['length_m']/dx)
                case['basin_bed_m']=[-depth]*2
                case['forcing']['tidal_amplitude_m']=control['tidal_amplitude_m']
                case['dt_s']=control['fine_exchange_dt_s'] if scheme=='fine' else control['exchange_dt_s']
                case['laws']['courant']=control['fine_courant'] if scheme=='fine' else control['courant']
            case['id']=control['id']+'-'+scheme
            case['duration_s']=control['duration_s']
            run(case,scheme,args.output/case['id'])
