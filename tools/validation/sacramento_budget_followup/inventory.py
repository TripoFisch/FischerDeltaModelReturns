"""Descriptive gate endpoint inventory; never scores a smaller flux mask."""
from collections import Counter
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import sys

def main(folder):
    folder=Path(folder);report=json.loads((folder/'run1/results.json').read_text());out={}
    for period in ('april','november'):
        raw=json.loads((folder/'raw-extra'/(period+'_gates.json')).read_text());by={sn:{} for sn in range(211,221)}
        for row in raw:
            t=int(datetime.strptime(row['date'].strip(),'%Y-%m-%d %H:%M').replace(tzinfo=timezone.utc).timestamp())+28800
            if t in by[row['SENSOR_NUM']]:raise ValueError('Explicit duplicate handling required')
            by[row['SENSOR_NUM']][t]=row
        for name,w in report['windows'].items():
            if name.startswith('november')!=(period=='november'):continue
            times=sorted({t for pair in w['covered_intervals_utc_seconds'] for t in pair});counts={}
            for sensor,values in by.items():
                count=Counter()
                for t in times:
                    row=values.get(t);v=row.get('value') if row else None
                    good=row is not None and isinstance(v,(int,float)) and 0<=v<=100 and not str(row.get('dataFlag') or '').strip()
                    count['missing_or_invalid' if not good else 'zero' if v==0 else 'positive']+=1
                counts[str(sensor)]={k:count[k] for k in ('positive','zero','missing_or_invalid')}
            out[name]={'mask_sha256':w['mask_sha256'],'unique_original_endpoints':len(times),'gate_endpoint_counts':counts,
                       'scope':'Descriptive raw endpoint inventory; no partial-mask residual score or discharge inference.'}
    return {'windows':out,'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.glob('raw-extra/*gates.json')}}

if __name__=='__main__':print(json.dumps(main(sys.argv[1]),indent=2))
