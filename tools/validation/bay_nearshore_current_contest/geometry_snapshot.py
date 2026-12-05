"""Retain only source coordinates and serialized topology for offline review."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    plan=json.loads(a.plan.read_text())
    inputs={k:plan['inputs'][k] for k in ['series','bay_geometry','coast_geometry']}
    assert all(sha(v['path'])==v['sha256'] for v in inputs.values())
    with np.load(inputs['series']['path']) as series:
        values={k:series[k] for k in ['bay_used','full_bay_x','full_bay_y','full_bay_lon','full_bay_lat','full_bay_depth','coast_x','coast_y','coast_lon','coast_lat']}
    for mesh in ['bay','coast']:
        geometry=json.loads(Path(inputs[mesh+'_geometry']['path']).read_text())
        for key in ['x','y','triangles','depth_m']:
            values[mesh+'_serialized_'+key]=np.asarray(geometry[key])
        if mesh=='bay':
            values['bay_inside_gate']=np.array([c=='1' for c in geometry['mouth']['inside']])
    np.savez_compressed(a.output,**values)
    Path(str(a.output)+'.json').write_text(json.dumps({'scope':'Geometry/source-coordinate subset only; no new model or observational analysis.',
        'inputs':inputs,'output_sha256':sha(a.output),'source_sha256':sha(__file__)},indent=2)+'\n')


if __name__=='__main__':
    main()
