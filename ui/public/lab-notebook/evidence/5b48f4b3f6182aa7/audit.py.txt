"""Independent scalar checks of retained curves and outcomes; no producer import."""
from bisect import bisect_right
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys

def volume(s,mask,mode,shift=0):
    times=[t+shift for t in s['times']];values=s['values'];parts=[]
    for start,end in mask:
        cursor=start
        while cursor<end:
            j=bisect_right(times,cursor)-1
            if j<0 or j>=len(times)-1 or times[j+1]-times[j]>s['max_gap_s']:return None
            q0,q1=values[j:j+2]
            if q0 is None or q1 is None:return None
            stop=min(end,times[j+1]);length=times[j+1]-times[j]
            if mode=='left':part=q0*(stop-cursor)
            elif mode=='right':part=q1*(stop-cursor)
            else:
                # Analytic antiderivative on the original native span.
                a,b=cursor-times[j],stop-times[j]
                part=q0*(b-a)+(q1-q0)*(b*b-a*a)/(2*length)
            parts.append(part);cursor=stop
    return math.fsum(parts)

def main(folder):
    folder=Path(folder);p=json.loads(gzip.decompress((folder/'prepared.json.gz').read_bytes()))
    r=json.loads((folder/'run1/results.json').read_text());checks=0
    coeff={'11390500':1,'feather_below_yuba':1,'bear':1,'CDR':1,'RCS':-1,'FWB':-1,'BSL':1,'11425500':-1}
    for name,w in r['windows'].items():
        sources=p['periods']['november' if name.startswith('november') else 'april'];mask=w['covered_intervals_utc_seconds']
        assert hashlib.sha256(json.dumps(mask,separators=(',',':')).encode()).hexdigest()==w['mask_sha256']
        assert math.fsum(b-a for a,b in mask)==w['hours']*3600;checks+=2
        for mode,case in w['aggregation_cases'].items():
            values={k:volume(s,mask,mode) for k,s in sources.items()}
            for k,v in values.items():assert math.isclose(v,case['boundary_volumes_m3'][k],rel_tol=0,abs_tol=1e-6);checks+=1
            for sc,row in case['storage_cases'].items():
                for reach,v in row['residual_m3'].items():
                    assert math.isclose(v/(w['hours']*3600),row['residual_m3s'][reach],rel_tol=0,abs_tol=1e-12);checks+=1
                assert abs(row['residual_m3']['wilkins_verona']+row['residual_m3']['verona_freeport']-row['residual_m3']['wilkins_freeport'])<1e-5;checks+=1
        baseline=w['aggregation_cases']['linear']['boundary_volumes_m3']
        for k,cs in w['clocks'].items():
            for shift,row in cs.items():
                v=volume(sources[k],mask,'linear',int(shift))
                assert row['full_original_mask_supported']==(v is not None);checks+=1
                if v is not None:
                    assert math.isclose(v,row['source_volume_m3'],rel_tol=0,abs_tol=1e-6);checks+=1
                    assert math.isclose((v-baseline[k])*coeff[k]/(w['hours']*3600),row['upper_change_m3s'],rel_tol=0,abs_tol=1e-12);checks+=1
        assert sum(w['gate_telemetry']['hours'].values())==w['hours'];checks+=1
    return {'status':'pass','scalar_checks':checks,'windows':len(r['windows']),
            'method':'Independent native-span antiderivative and endpoint holds; verifies every source/operator volume, original mask, clock availability and cancellation. No import of producer code.',
            'prepared_sha256':hashlib.sha256((folder/'prepared.json.gz').read_bytes()).hexdigest(),
            'results_sha256':hashlib.sha256((folder/'run1/results.json').read_bytes()).hexdigest(),
            'audit_code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}

if __name__=='__main__':print(json.dumps(main(sys.argv[1]),indent=2))
