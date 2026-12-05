"""Record exact native receiver containment and relocation on both geometries."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('binary',type=Path);p.add_argument('branches',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    receipt={'binary_sha256':sha(a.binary),'scope':'Exact native receiver tests; positive normal leaves Bay.150m probes are diagnostics, whereas paired1m containment is the interface gate. Donor-side points should not be classified as receiver-water.', 'branches':{}}
    for branch in ['archived','repaired']:
        data=json.loads(subprocess.check_output([str(a.binary),str(a.branches/branch)],timeout=60))
        out=a.out/(branch+'.json');out.write_text(json.dumps(data,indent=2)+'\n')
        summary={}
        for offset in [-150.,-1.,0.,1.,150.]:
            for receiver in ['bay','coast']:
                rows=[r for r in data['rows'] if r['offset_outward_from_bay_m']==offset and r['receiver']==receiver]
                distances=[r['near']['displacement_m'] for r in rows if r['near'] is not None]
                summary[f'{receiver}_offset_{offset:g}']={'samples':len(rows),'direct_contains':sum(r['direct_triangle'] is not None for r in rows),
                    'accepted':sum(r['accepted'] for r in rows),'max_relocation_m':max(distances) if distances else None,
                    'failures':[{k:r[k] for k in ['bay_edge','source_xy','direct_triangle','near']} for r in rows if r['direct_triangle'] is None]}
        receipt['branches'][branch]={'file_sha256':sha(out),'panels':summary}
    (a.out/'summary.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:{z:v for z,v in r['panels'].items() if z in ['coast_offset_0','coast_offset_1','coast_offset_150','bay_offset_-1']} for k,r in receipt['branches'].items()}))


if __name__=='__main__':main()
