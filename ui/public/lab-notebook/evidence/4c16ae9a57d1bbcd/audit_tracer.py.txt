"""Independent peer audit of parent-owned tracer receipts; no engine imports."""
import argparse,hashlib,json
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);a=p.parse_args();root=a.root
    checks=0;errors=[];pairs=[];files=[];schema=set()
    def compare(x,y,path):
        nonlocal checks
        if isinstance(x,dict) and isinstance(y,dict):
            for k in x.keys()^y.keys():schema.add(path+'/'+k)
            for k in x.keys()&y.keys():compare(x[k],y[k],path+'/'+k)
        elif isinstance(x,list) and isinstance(y,list):
            checks+=1
            if len(x)!=len(y):errors.append([path,'length'])
            for i,(u,v) in enumerate(zip(x,y)):compare(u,v,path+'/'+str(i))
        else:
            checks+=1
            if x!=y:errors.append([path,x,y])
    def read(path):return [json.loads(line) for line in path.read_text().splitlines()]
    for aa,bb in [('results-fixed-f6/baseline-chipps.jsonl','results-f3/chipps-00.jsonl'),('results-fixed-f6/baseline-gate.jsonl','results-f3/gate_inside-00.jsonl'),('results-fixed-f6/baseline-deep.jsonl','results-deep-f5/published-00.jsonl')]:
        left,right=read(root/aa),read(root/bb);before=len(errors);compare(left,right,aa)
        pairs.append({'a':aa,'b':bb,'rows':len(left),'differences':len(errors)-before,
                      'sha256_a':hashlib.sha256((root/aa).read_bytes()).hexdigest(),'sha256_b':hashlib.sha256((root/bb).read_bytes()).hexdigest()})
    parity_checks=checks;fields=['in_water','canal_in_water','canal_exported','network_to_sea','mesh_to_sea','exported','diverted','lost_at_join','unsupported_at_join']
    for directory in ['results-f3','results-deep-f5','results-fixed-f6','results-mc-f7']:
        for f in sorted((root/directory).glob('*.jsonl')):
            rows=read(f);maximum=0.;before=len(errors);previous=None
            for i,r in enumerate(rows):
                delta=sum(r[k] for k in fields)-r['released'];maximum=max(maximum,abs(delta));checks+=1
                if abs(delta)>1e-6:errors.append([str(f),i,'mass',delta])
                gg=r.get('golden_gate')
                if gg:
                    valid=[gg['ever_returned']<=gg['ever_exited']<=r['released'],gg['return_crossings']<=gg['exit_crossings'],gg['exit_crossings']>=gg['ever_exited']];checks+=len(valid)
                    if not all(valid):errors.append([str(f),i,'gate bounds'])
                    if previous:
                        checks+=4
                        if any(gg[k]<previous[k] for k in ['ever_exited','ever_returned','exit_crossings','return_crossings']):errors.append([str(f),i,'nonmonotone'])
                    previous=gg
            files.append({'file':str(f.relative_to(root)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'rows':len(rows),'maximum_recomputed_mass_error':maximum,'failed_checks':len(errors)-before,'final_lost_mass':rows[-1]['lost_at_join'] if rows else None})
    out={'passed':not errors,'parity_checks_including_list_lengths':parity_checks,'mass_and_gate_checks':checks-parity_checks,'total_checks':checks,'parity_pairs':pairs,
         'schema_difference_paths':sorted(schema),'files':files,'errors':errors[:20],
         'review_scope':'Read-only peer review, exact common-field parity and independent ledger/count checks from saved JSONL; no numerical engine/score function imported. Additive schema fields are recorded. Does not independently reconstruct every individual tag trajectory or physical mouth geometry.',
         'interpretation':['Conservative equal-unit-mass dye only; count fractions are not general weathering mass fractions.','Gate observations occur every300s, so brief leave/return between samples may be missed.','Global gate state correctly distinguishes network/canals (inside), coast (outside) and Bay physicalmouth mask; network handoff alone is not a Gate exit.','Any lost/unsupported mass remains censored, not assigned a physical position.','Same released point, phase and archived field control are numerical reproducibility; approximate user location is not exact browser-click parity.','Raw velocity control intentionally violates matched seam discharge and has shorter support; compare fixed common horizons.']}
    print(json.dumps(out,indent=2))
    if errors:raise SystemExit(1)

if __name__=='__main__':main()
