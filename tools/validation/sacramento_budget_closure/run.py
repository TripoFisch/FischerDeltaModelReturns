"""Reproduce same-mask residuals and jointly expose unchanged sensitivities."""
from __future__ import annotations
import gzip
import hashlib
import json
import resource
import sys
from datetime import datetime, timezone
from pathlib import Path
import model

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(input_root, output):
    input_root, output = Path(input_root),Path(output)
    if output.exists():
        raise FileExistsError('Use a fresh output directory')
    plan = json.loads((HERE/'plan.json').read_text())
    freeze = json.loads((HERE/'freeze.json').read_text())
    if sha(HERE/'plan.json') != freeze['plan_sha256']:
        raise ValueError('Frozen plan changed')
    for name, expected in freeze['prior_inputs'].items():
        if sha(input_root/name) != expected:
            raise ValueError('Prior source changed: '+name)
    measurement = json.loads((input_root/'river_measurement_audit/results_summary.json').read_text())['results']
    with gzip.open(input_root/'sacramento_storage_operations/results/20261204-full-results.json.gz','rt') as file:
        storage = json.load(file)
    declared = {'started_utc':datetime.now(timezone.utc).isoformat(),'freeze':freeze,
                'code_sha256':{p.name:sha(p) for p in [HERE/'model.py',Path(__file__)]}}
    windows = {name:model.join_window(measurement['windows'][name],storage['windows'][name],
        plan['measurement_fractions'],plan['storage_cases'],measurement['plan']['upper_coefficients']) for name in plan['windows']}
    result = {'schema':1,'classification':plan['classification'],'declaration':declared,'windows':windows,
        'new_measured_flux_added':False,'production_changed':False,
        'independent_event':'Not scored: no eligible new complete return-flow or connected-storage package established; prior five windows reused.',
        'unbounded_terms':['actual gauge errors','old reach-wide geometry error','Sutter and other lateral storage','unmeasured managed returns/withdrawals','Tisdale flow','local runoff and routing'],
        'resource_usage':{'cpu_seconds':resource.getrusage(resource.RUSAGE_SELF).ru_utime+resource.getrusage(resource.RUSAGE_SELF).ru_stime,
                          'max_rss_kib_linux':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}}
    output.mkdir(parents=True)
    (output/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({name:{'hours':w['hours'],'median_upper_m3s':w['cases']['width_median']['residual_m3s']['wilkins_verona'],
        'median_five_percent':w['cases']['width_median']['upper_joint_sensitivity']['scenarios'][1]} for name,w in windows.items()},indent=2))


if __name__ == '__main__':
    run(*sys.argv[1:])
