"""Pre-outcome initial-state periodic pressure/continuity cycle prediction."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np


def schedule(duration,courant,equal):
    limit=courant*125/np.sqrt(9.81*40)
    if equal:return [duration/np.ceil(duration/limit)]*int(np.ceil(duration/limit))
    count=int(duration//limit)
    steps=[limit]*count
    if duration-sum(steps)>1e-9:steps.append(duration-sum(steps))
    return steps


def prediction(clock,courant,equal):
    steps=sum([schedule(dt,courant,equal) for dt in clock],[])
    values=[]
    for mode in range(1,17):
        omega=2*np.sqrt(9.81*40)/125*np.sin(np.pi*mode/32)
        cycle=np.eye(2)
        for h in steps:
            cycle=np.array([[1-h*h*omega*omega,h],[-h*omega*omega,1.]])@cycle
        radius=float(max(abs(np.linalg.eigvals(cycle))))
        values.append({'mode':mode,'omega_rads':float(omega),'radius':radius,
                       'log_growth_per_s':float(np.log(radius)/sum(clock))})
    return {'clock_s':clock,'steps_s':steps,'modes':values,'largest':max(values,key=lambda r:r['radius'])}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);args=p.parse_args()
    result={'classification':'initial homogeneous periodic grid; no friction, nonlinear advection or changing depth; frozen before native held-out outcomes',
            'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'cases':{}}
    for clock,courant in [([17],.4),([37],.7),([53],.9),([17,37,53,11],.7),([37],.4),([37],.9),([37],.55)]:
        key=f'{clock}-C{courant}'
        result['cases'][key]={scheme:prediction(clock,courant,scheme=='equal') for scheme in ('baseline','equal')}
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
