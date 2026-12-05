"""Append exact F32 streamfunction fields; never alter the baseline carrier."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import shutil
import numpy as np

FIELD_NAMES = ('transport_psi_hi','transport_psi_lo','transport_bubble_hi','transport_bubble_lo')
SERIES_SHA = '300054746441f531f7da0dd9a91b52942b61a6e86055198c83be02df9004b86c'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def split64(values):
    a=np.asarray(values,dtype=np.float64)
    if not np.isfinite(a).all():raise ValueError('Streamfunction must be finite')
    hi=a.astype(np.float32);lo=(a-hi.astype(float)).astype(np.float32)
    if not np.isfinite(hi).all() or not np.isfinite(lo).all():raise ValueError('Streamfunction exceeds F32 encoding')
    reconstructed=hi.astype(float)+lo.astype(float)
    if not np.all(abs(reconstructed-a)<=abs(a)*2**-46+1e-30):
        raise ValueError('Hi/lo streamfunction precision check failed')
    return hi,lo


def validate(times,psi,bubble,expected_times,nodes):
    t=np.asarray(times);p=np.asarray(psi);b=np.asarray(bubble)
    if t.ndim!=1 or not np.array_equal(t,expected_times) or not np.all(np.diff(t)==3600):
        raise ValueError('Candidate must cover exactly all337 frozen hourly knots')
    if p.shape!=(337,nodes) or b.shape!=p.shape or not np.isfinite(p).all() or not np.isfinite(b).all():
        raise ValueError('Candidate streamfunction shape or finite support changed')
    if np.any(b[-1]!=0):raise ValueError('Unused final bubble must be explicitly zero')
    return split64(p)+split64(b)


def eligibility(prototype,rejected_diagnostic,times):
    if not isinstance(prototype,dict) or prototype.get('completed') is not True:
        raise ValueError('Complete physical provenance receipt is required')
    expected=[(i,f,float(t+f*3600)) for i,t in enumerate(times) for f in ([0.,.25,.5,.75] if i<len(times)-1 else [0.])]
    rows=prototype.get('rows',[])
    if (prototype.get('declared_points')!=1345 or len(expected)!=1345
            or [(r.get('hour_index'),r.get('fraction'),r.get('time')) for r in rows]!=expected
            or prototype.get('coefficient_failures')!=[]):
        raise ValueError('All1345 physical points and zero coefficient failures required')
    failed=[]
    for row in rows:
        if 'error' in row:raise ValueError('Physical evaluation errors cannot enter diagnostic execution')
        modes=[]
        for mode in ['float64','serialized_hi_lo']:
            gates=row.get(mode,{}).get('gates',{})
            if set(gates)!={'flux','speed','gradient','tangent_jump'} or any(type(v) is not bool for v in gates.values()):
                raise ValueError('Complete original gate decisions required')
            if gates['flux'] is not True or gates['speed'] is not True:
                raise ValueError('Rejected diagnostics still require every flux and speed gate')
            modes.extend(mode+':'+key for key,value in gates.items() if not value)
        if modes:failed.append({'hour_index':row['hour_index'],'fraction':row['fraction'],'failed_gates':modes})
        if row.get('passed') is not (not modes):raise ValueError('Original per-point gate label inconsistent')
    declared=prototype.get('native_candidate_eligible')
    if type(declared) is not bool or declared is not (not failed):raise ValueError('Original physical eligibility label inconsistent')
    if not declared and not rejected_diagnostic:
        raise ValueError('Full1345-point physical eligibility failed; default candidate serialization remains forbidden')
    if rejected_diagnostic and declared:raise ValueError('Rejected-diagnostic mode requires an actually rejected candidate')
    return {'mode':'rejected_diagnostic' if rejected_diagnostic else 'eligible_research',
            'promotion_forbidden':bool(rejected_diagnostic),'native_candidate_eligible':declared,
            'failed_physical_points':failed}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--baseline',type=Path,required=True,help='prior fields-h2 directory')
    ap.add_argument('--candidate',type=Path,required=True,help='NPZ with t,psi,bubble')
    ap.add_argument('--prototype-receipt',type=Path,required=True)
    ap.add_argument('--rejected-diagnostic',action='store_true',help='Explicit post-outcome, nonpromotable gradient/jump failure study; defaults still reject')
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    import fdmr_py
    series=args.baseline/'series.npz'
    if sha(series)!=SERIES_SHA:raise ValueError('Frozen baseline series identity changed')
    prior=args.baseline/'branches/control'
    geo=json.loads((prior/'geometry/coast.json').read_text());n=len(geo['x'])
    with np.load(series) as base:
        times=base['t'];used=base['bay_used']
        expected={reach:{k:base[reach+'_control_'+k][...,used] if reach=='bay' else base[reach+'_control_'+k]
                         for k in ['u','v','level']} for reach in ['bay','coast']}
    with np.load(args.candidate) as candidate:
        encoded=validate(candidate['t'],candidate['psi'],candidate['bubble'],times,n)
    # Retain a complete parseable receipt, but field serialization is not a
    # substitute for physical/native eligibility gates evaluated afterward.
    prototype=json.loads(args.prototype_receipt.read_text())
    status=eligibility(prototype,args.rejected_diagnostic,times)
    if (prototype.get('input_sha256')!=sha(series) or prototype.get('coefficients_sha256')!=sha(args.candidate)
            or prototype.get('geometry_sha256')!={reach:sha(prior/'geometry'/(reach+'.json')) for reach in ['bay','coast']}):
        raise ValueError('Physical eligibility receipt does not belong to these exact coefficients/source/serialized geometries')
    lookup={int(t):i for i,t in enumerate(times)}
    for reach in ['bay','coast']:
        seen=[]
        for path in sorted((prior/reach).glob('*.fdf')):
            _,dims,count,layers,steps,start,step,fields=fdmr_py.read_field_file(str(path))
            if dims!=2 or layers!=1 or step!=3600:raise ValueError('Unexpected consumed baseline geometry/clock')
            stamps=[start+j*step for j in range(steps)];ix=[lookup[t] for t in stamps];seen.extend(stamps)
            decoded={k:np.asarray(v,dtype=float).reshape(steps,count) for k,_,v in fields if k in ['u','v','level']}
            if set(decoded)!={'u','v','level'}:raise ValueError('Consumed baseline water field missing')
            for k in decoded:
                if not np.array_equal(decoded[k],expected[reach][k][ix]):
                    raise ValueError('Prototype source series differs from actual consumed FDF: '+reach+'/'+k)
        if seen!=times.tolist():raise ValueError('Consumed source clock differs from prototype')
    args.out.mkdir(parents=True,exist_ok=False)
    root=args.out/'branches';root.mkdir()
    (root/'control').symlink_to(prior.resolve(),target_is_directory=True)
    dest=root/'E3';dest.mkdir();shutil.copytree(prior/'geometry',dest/'geometry')
    shutil.copy2(prior/'index.json',dest/'index.json')
    for reach in ('bay','delta','canals'):(dest/reach).symlink_to((prior/reach).resolve(),target_is_directory=True)
    (dest/'coast').mkdir()
    seen=[];records=[]
    for path in sorted((prior/'coast').glob('*.fdf')):
        reach,dims,count,layers,steps,start,step,fields=fdmr_py.read_field_file(str(path))
        if dims!=2 or count!=n or layers!=1 or step!=3600:raise ValueError('Unexpected baseline FDF geometry/clock')
        stamps=[start+j*step for j in range(steps)]
        ix=[lookup[t] for t in stamps];seen.extend(stamps)
        if any(k in FIELD_NAMES for k,_,_ in fields):raise ValueError('Control already carries a transport correction')
        rows=[(k,unit,False,values) for k,unit,values in fields]
        rows.extend((k,'m3/s',False,a[ix].ravel().tolist()) for k,a in zip(FIELD_NAMES,encoded,strict=True))
        target=dest/'coast'/path.name
        fdmr_py.write_field_file(str(target),reach,dims,count,layers,steps,start,step,rows)
        header=target.read_bytes()[:8]
        if header[:4]!=b'FDF1' or int.from_bytes(header[4:6],'little')!=2:
            raise ValueError('Corrected transport requires rebuilt binding writing FDFmajor2; old readers must reject it')
        held=fdmr_py.read_field_file(str(target))
        if tuple(held[:7])!=(reach,dims,count,layers,steps,start,step):raise ValueError('Serialized FDF header changed')
        back={k:(unit,np.asarray(v,dtype=np.float64)) for k,unit,v in held[7]}
        for k,unit,_,values in rows:
            if back[k][0]!=unit or not np.array_equal(back[k][1],np.asarray(values,dtype=np.float64)):
                raise ValueError('F32 round-trip changed core or encoded transport field: '+k)
        records.append({'source':str(path),'source_sha256':sha(path),'file':str(target),'sha256':sha(target),'knots':steps})
    if seen!=times.tolist():raise ValueError('Output duplicates, omits or adds a frozen hour')
    receipt={'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'complete':True,'core_fields_exact':True,**status,
             'knots':len(times),'nodes':n,'geometry_sha256':sha(prior/'geometry/coast.json'),
             'source_sha256':sha(__file__),'plan_sha256':sha(Path(__file__).with_name('plan.json')),
             'python_binding_sha256':sha(fdmr_py.__file__),
             'series_sha256':sha(series),'candidate_sha256':sha(args.candidate),'prototype_receipt_sha256':sha(args.prototype_receipt),
             'prototype_receipt':prototype,'files':records,'fields':list(FIELD_NAMES),'encoding':'FDFmajor2; F32 hi+lo, unitsm3/s',
             'rejected_diagnostic_amendment_sha256':sha(Path(__file__).with_name('rejected-diagnostic-amendment.json')) if args.rejected_diagnostic else None,
             'scope':'Serialization/control-identity proof only. Native sampler proof required before radar/dye interpretation. Explicit rejected_diagnostic remains physically ineligible and forbidden from promotion regardless of later scores. No baseline projection.'}
    (args.out/'receipt.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:receipt[k] for k in ['complete','core_fields_exact','knots','nodes']}))


if __name__=='__main__':main()
