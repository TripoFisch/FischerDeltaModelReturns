"""Complete physical screen of the original rejected field; never admits it."""
import argparse
import json
import time
from pathlib import Path

import numpy as np

from tools.validation.coastal_flux_e3.method import interpolate_psi, split_float32
from tools.validation.coastal_join_cubic.diagnostics import diagnostics
from tools.validation.coastal_join_cubic.method import Constrained
from tools.validation.coastal_join_cubic.model import Inputs
from tools.validation.coastal_join_cubic.probe import sha, write


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path);p.add_argument('previous',type=Path);p.add_argument('output',type=Path)
    p.add_argument('amendment',type=Path)
    a=p.parse_args();a.output.mkdir(exist_ok=False)
    amendment=json.loads(a.amendment.read_text());prior=json.loads((a.previous/'results.json').read_text())
    assert sha(a.previous/'results.json')==amendment['original_results_sha256']
    assert sorted(prior['solver_failures'])==sorted(amendment['original_failed_tasks'])
    assert prior['completed'] and len(prior['tasks'])==673 and prior['support']=='full'
    plan=json.loads((a.previous/'declaration.json').read_text())['plan']
    i=Inputs(a.root);m=i.model;c=Constrained(i,plan)
    began=time.monotonic();hours={};bubbles={};hashes={}
    for index in range(337):
        path=a.previous/'tasks'/f'hour-{index:03d}'/'solution.npz'
        hours[index]=np.load(path)['psi'];hashes[str(path.relative_to(a.previous))]=sha(path)
    for index in range(336):
        folder=a.previous/'tasks'/f'interval-{index:03d}'
        receipt=json.loads((folder/'result.json').read_text())
        if receipt['success']:
            path=folder/'solution.npz';bubbles[index]=np.load(path)['bubble']
        else:
            path=folder/'unaccepted.npz';z=np.load(path)
            bubbles[index]=z['original_lift']+c.free@z['returned_free']
        hashes[str(path.relative_to(a.previous))]=sha(path)
    declaration={'amendment':amendment,'amendment_sha256':sha(a.amendment),'original_plan':plan,
        'source_sha256':sha(__file__),'original_task_payload_sha256':hashes,
        'input_sha256':sha(i.path),'geometry_sha256':{'bay':sha(i.geo_path),'coast':sha(i.coast_geo_path)}}
    write(a.output/'declaration.json',declaration)
    for first in range(0,337,42):
        selected=list(range(first,min(337,first+42)));intervals=[k for k in selected if k<336]
        np.savez_compressed(a.output/f'coefficients-{first:03d}.npz',edges=m.edges,triangles=m.tri,
            representation='P3-Bernstein',vertex_count=m.n,local_order='300,030,003,210,120,021,012,102,201,111',
            hour_indices=selected,psi=np.array([hours[k] for k in selected]),
            interval_indices=intervals,bubble=np.array([bubbles[k] for k in intervals]).reshape(len(intervals),m.dof_n))
    def decode(part):return sum(v.astype(float) for v in split_float32(part))
    dh={k:decode(v) for k,v in hours.items()};db={k:decode(v) for k,v in bubbles.items()}
    result={'completed':False,'admitted':False,'all_gates_pass':False,'native_candidate_eligible':False,
        'all_physical_gates_pass':False,'promotion_forbidden':True,'support':'full-non-admitting-diagnostic',
        'original_solver_failures':prior['solver_failures'],'original_results_sha256':sha(a.previous/'results.json'),
        'scope':'No optimizer rerun, changed coefficient, time removal or status override. Exact original accepted endpoints and all original returned interval bubbles; independent full physical audit still required.','rows':[]}
    for index in range(337):
        fractions=(0.,.25,.5,.75) if index<336 else (0.,)
        for fraction in fractions:
            psi=hours[index] if fraction==0 else interpolate_psi(hours[index],hours[index+1],bubbles[index],fraction)
            decoded=dh[index] if fraction==0 else interpolate_psi(dh[index],dh[index+1],db[index],fraction)
            fields=i.fields(index,fraction)
            result['rows'].append({'label':f'{index}-{fraction}','hour_index':index,'fraction':fraction,
                'time':float(i.times[index]+fraction*3600),'float64':diagnostics(i,fields,psi),
                'serialized_hi_lo':diagnostics(i,fields,decoded)})
        if index%12==0:
            write(a.output/'progress.json',{'hour_completed':index,'physical_points':len(result['rows']),'admitted':False})
            print(json.dumps({'hour_completed':index,'points':len(result['rows'])}),flush=True)
    result.update(completed=True,points=len(result['rows']),elapsed_s=time.monotonic()-began,
        all_physical_gates_pass=all(all(row[mode]['gates'].values()) for row in result['rows'] for mode in ('float64','serialized_hi_lo')))
    write(a.output/'results.json',result)
    print(json.dumps({k:v for k,v in result.items() if k!='rows'}),flush=True)


if __name__=='__main__':main()
