"""Reuse the prior independent raw-budget audit; compare exact common clocks."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np
from score import levels
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'gate_coupling_prototype'))
from audit import audit_case


def compare(a,b,lengths):
    times,ia,ib=np.intersect1d(a['time_s'],b['time_s'],return_indices=True)
    if not np.array_equal(times,a['time_s']):
        raise ValueError('fine reference missing candidate times; comparison refused')
    dz=levels(a['gate_volume_m3'][ia],lengths)-levels(b['gate_volume_m3'][ib],lengths)
    du=a['gate_face_velocity_ms'][ia]-b['gate_face_velocity_ms'][ib]
    return {'exact_common_samples':len(times),'duration_s':float(times[-1]),
            'velocity_rms_ms':float(np.sqrt(np.mean(du**2))),'velocity_max_ms':float(np.max(abs(du))),
            'surface_rms_m':float(np.sqrt(np.mean(dz[:,:,0]**2))),
            'interface_rms_m':float(np.sqrt(np.mean(dz[:,:,1:-1]**2))),
            'final_dye_by_owner_kg':{owner:float(a[key][-1].sum()) for owner,key in
                                   [('gate','gate_dye_kg'),('basins','basin_dye_kg')]}}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('results',type=Path);p.add_argument('original_fine',type=Path);p.add_argument('output',type=Path)
    args=p.parse_args();result={'classification':'synthetic numerical references; no measured skill','cases':{}}
    for folder in sorted(args.results.iterdir()):
        if not (folder/'witness.npz').is_file():continue
        dec=json.loads((folder/'declaration.json').read_text())
        row={'audit':audit_case(folder)}
        if row['audit']['case_status']=='completed':
            a=np.load(folder/'witness.npz')
            if folder.name=='exposed_equal_full-equal':
                b=np.load(args.original_fine)
            elif not folder.name.endswith('-fine'):
                b=np.load(folder.with_name(folder.name.rsplit('-',1)[0]+'-fine')/'witness.npz')
            else:b=a
            row['comparison']=compare(a,b,dec['cell_lengths_m'])
        result['cases'][folder.name]=row
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
