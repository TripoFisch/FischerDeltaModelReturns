"""Independent explicit segment-loop check of retained crossing flux totals."""
import argparse,json
from pathlib import Path
import numpy as np

def main():
    p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,default=Path(__file__).parent/'evidence');a=p.parse_args()
    z=np.load(a.evidence/'flux-traces.npz');r=json.loads((a.evidence/'results.json').read_text());checks=[]
    for variant in ['dsm2','ours']:
        t=z[variant+'_time'];q=z[variant+'_delta_q'];positive=negative=0.
        for j in range(q.shape[1]):
            for i in range(len(t)-1):
                left,right=float(q[i,j]),float(q[i+1,j]);duration=float(t[i+1]-t[i]);whole=(left+right)*duration/2
                if duration!=3600:raise ValueError('Missing hourly interval')
                if left*right>=0:
                    if whole>=0:positive+=whole
                    else:negative-=whole
                elif left>0:
                    fraction=left/(left-right);positive+=left*fraction*duration/2;negative+=-right*(1-fraction)*duration/2
                else:
                    fraction=-left/(right-left);negative+=-left*fraction*duration/2;positive+=right*(1-fraction)*duration/2
        expected=r['probe'][variant]['total_across_individual_crossings']
        errors={'positive_m3':positive-expected['outward'],'negative_m3':negative-expected['inward'],
                'net_m3':float(np.trapezoid(q.sum(axis=1),t))-expected['net_outward']}
        if any(abs(v)>1e-4 for v in errors.values()):raise ValueError(errors)
        checks.append({'variant':variant,'errors':errors})
    print(json.dumps({'passed':True,'checks':checks},indent=2))

if __name__=='__main__':main()
