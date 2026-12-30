"""A per-site loss guard is independent of the grand average."""
import json
from pathlib import Path
import sys
import numpy as np
from aggregate import roll


def summary(folder):
    cases = {}
    for key in ('08-19','09-03','10-03','10-18','11-02','11-19'):
        main = key == '11-19'
        path = folder if main else folder/key
        if main:
            base = json.loads((folder/'compare-temperature.json').read_bytes())['metrics']['all']
        else:
            base = json.loads((path/'transfer.json').read_bytes())['temperature']['scores']
        if main:
            for label in ("mean", "hold"):
                base[label]["stations"] = base[label].pop("sites")
        scores = {k:base[k] for k in ('mean','hold')}
        scores.update(json.loads((path/'mixture.json').read_bytes()))
        cases[key] = {'temperature':{'eligible':True,'scores':scores}}
    report={}
    for subset in ('all','earlier'):
        sub = {k:v for k,v in cases.items() if subset=='all' or k!='11-19'}
        result = report[subset] = {key:roll(sub,'temperature',key) for key in cases['11-19']['temperature']['scores'] if key not in ('mean','hold')}
        # On shared sites only. No held forecast where a thermometer was absent at the cutoff.
        for mode in ['hold','mean',*list(result)]:
            common=[]
            for c in sub.values():
                scores=c['temperature']['scores']
                common.append(float(np.mean([scores[mode]['stations'][s]['rmse'] for s in scores['hold']['stations']])))
            result[mode+'_common'] = float(np.mean(common))
    return {'summary':report,'by_issue':cases}


if __name__ == '__main__':
    print(json.dumps(summary(Path(sys.argv[1])),indent=2,allow_nan=False))
