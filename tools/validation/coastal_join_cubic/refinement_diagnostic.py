"""Test every formerly failed interval with its original accepted endpoints."""
import argparse
import json
import shutil
from pathlib import Path

import numpy as np

from tools.validation.coastal_flux_e3.method import interpolate_psi, split_float32
from tools.validation.coastal_join_cubic.diagnostics import diagnostics
from tools.validation.coastal_join_cubic.model import Inputs
from tools.validation.coastal_join_cubic.probe import initialize, sha, task, write


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path);p.add_argument('previous',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args();a.output.mkdir(exist_ok=False);(a.output/'tasks').mkdir()
    prior=json.loads((a.previous/'results.json').read_text())
    assert prior['completed'] and prior['solver_failures']
    plan_path=Path(__file__).parent/'refinement-plan.json';plan=json.loads(plan_path.read_text())
    labels=sorted(prior['solver_failures']);assert all(x.startswith('interval-') for x in labels)
    indices=[int(x.split('-')[1]) for x in labels]
    endpoints={}
    for k in sorted({v for i in indices for v in (i,i+1)}):
        source=a.previous/'tasks'/f'hour-{k:03d}'/'solution.npz'
        folder=a.output/'tasks'/f'hour-{k:03d}';folder.mkdir()
        shutil.copyfile(source,folder/'solution.npz');endpoints[str(k)]=sha(source)
    write(a.output/'declaration.json',{'plan':plan,'plan_sha256':sha(plan_path),
        'prior_results_sha256':sha(a.previous/'results.json'),'failed_intervals':indices,
        'accepted_endpoint_sha256':endpoints,'scope':'One refinement hypothesis, exact original accepted endpoints; no complete candidate admission.'})
    initialize(a.root,a.output,plan)
    receipts=[task(('interval',index)) for index in indices]
    i=Inputs(a.root);rows=[]
    for receipt in receipts:
        if not receipt['success']:continue
        k=receipt['index'];left=np.load(a.output/'tasks'/f'hour-{k:03d}'/'solution.npz')['psi']
        right=np.load(a.output/'tasks'/f'hour-{k+1:03d}'/'solution.npz')['psi']
        bubble=np.load(a.output/'tasks'/f'interval-{k:03d}'/'solution.npz')['bubble']
        packed=[sum(x.astype(float) for x in split_float32(part)) for part in (left,right,bubble)]
        np.savez_compressed(a.output/f'interval-{k:03d}-returned.npz',left=left,right=right,bubble=bubble)
        old=json.loads((a.previous/'tasks'/f'interval-{k:03d}'/'result.json').read_text())
        row={'label':f'interval-{k:03d}','index':k,'original_status':old['status'],
            'refinement_status':receipt['status'],'admitted':False,'fractions':[]}
        for fraction in (.25,.5,.75):
            fields=i.fields(k,fraction)
            row['fractions'].append({'fraction':fraction,'float64':diagnostics(i,fields,interpolate_psi(left,right,bubble,fraction)),
                'serialized_hi_lo':diagnostics(i,fields,interpolate_psi(*packed,fraction))})
        rows.append(row)
    passed=(all(r['success'] for r in receipts) and len(rows)==len(indices)
        and all(all(f[mode]['gates'].values()) for row in rows for f in row['fractions'] for mode in ('float64','serialized_hi_lo')))
    result={'admitted':False,'all_solve_and_physical_checks_pass':passed,'tasks':receipts,'rows':rows,
        'original_results_sha256':sha(a.previous/'results.json'),
        'scope':'Independent failed-interval physical review required before uniformly rebuilt development/full cohort. No tolerance/status override.'}
    write(a.output/'diagnosis.json',result);write(a.output/'results.json',result)
    print(json.dumps({'passed':passed,'intervals':indices,'statuses':[r['status'] for r in receipts]}))


if __name__=='__main__':main()
