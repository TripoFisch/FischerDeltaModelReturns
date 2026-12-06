"""Strict causal baseline and shared-support scoring contract."""
from __future__ import annotations
import hashlib
import math
import numpy as np

BASELINES=('persistence','previous_24h_repeat','preceding_25h_mean')

def native_template(quality_rows,origin,max_age=21600):
    """Exact UTC previous-day pattern; only carry QA-retained earlier raw rows."""
    retained={int(r['utc']):float(r['source_value']) for r in quality_rows if r['retained']}
    if not retained or max(retained)>origin-1800:raise ValueError('native rows violate input latency')
    source_times=np.array(sorted(retained));template=np.arange(origin-86400+900,origin+1,900)
    values=[];fills=[]
    for t in template:
        index=np.searchsorted(source_times,t,side='right')-1
        if index<0:raise ValueError('native template would backfill from a later observation')
        source_time=int(source_times[index]);age=int(t-source_time)
        if age>max_age:raise ValueError('native template carry exceeds6h')
        values.append(float(np.float32(retained[source_time])))
        if age:fills.append({'utc':int(t),'method':'carry_forward','age_s':age,'source_time':source_time})
    return template,np.asarray(values),fills

def qa(row):
    return row[1] is not None and math.isfinite(row[1]) and 0 <= row[1] <= 60000 and not str(row[2] or '').strip()

def accepted(rows,origin=None,available_by=None,latency=1800):
    kept=[];reasons={}
    for r in rows:
        reason=('qa' if not qa(r) else 'after_event_cutoff' if origin is not None and r[0]>origin-latency else
                'after_availability_cutoff' if available_by is not None and (len(r)<4 or r[3] is None or r[3]>available_by) else None)
        if reason:reasons[reason]=reasons.get(reason,0)+1
        else:kept.append(r)
    return kept,reasons

def baselines(rows,origin,targets,available_by=None,latency=1800,min_mean=50):
    valid,reasons=accepted(rows,origin,available_by,latency)
    bytime={int(r[0]):float(r[1]) for r in valid}
    out={k:np.full(len(targets),np.nan) for k in BASELINES}
    last=max(bytime,default=None)
    if last is not None and origin-last<=3600:out['persistence'][:]=bytime[last]
    # The full preceding 25h window ends at the origin; no phase shift to conceal latency.
    mean=[v for t,v in bytime.items() if origin-25*3600<t<=origin]
    if len(mean)>=min_mean:out['preceding_25h_mean'][:]=np.mean(mean)
    for i,t in enumerate(targets):
        prior=origin-86400+((int(t)-origin-1)%86400)+1
        if prior in bytime:out['previous_24h_repeat'][i]=bytime[prior]
    return out,{'accepted':len(valid),'rejected':reasons,'latest':last,'age_seconds':origin-last if last is not None else None,'mean_window_n':len(mean),'availability_enforced':available_by is not None,'latency_seconds':latency}

def metrics(errors):
    errors=np.asarray(errors)
    return {'n':int(len(errors)),'mae':float(np.mean(abs(errors))),'rmse':float(np.sqrt(np.mean(errors**2))),'bias':float(np.mean(errors))}

def score(times,observed,predictions,sites,origin,cutoff,western=('PCT','CSE','EMM')):
    times=np.asarray(times);observed=np.asarray(observed)
    if observed.shape!=(len(times),len(sites)):raise ValueError('observation support mismatch')
    if any(np.asarray(v).shape!=observed.shape for v in predictions.values()):raise ValueError('prediction support mismatch')
    common=np.isfinite(observed)&(observed>=0)&(times[:,None]>origin)&(times[:,None]<=cutoff)
    for values in predictions.values():common&=np.isfinite(values)&(np.asarray(values)>=0)
    rows=[]
    groups={'all':np.ones(len(sites),bool),'western':np.array([s in western for s in sites]),'interior':np.array([s not in western for s in sites])}
    groups.update({'station:'+s:np.arange(len(sites))==i for i,s in enumerate(sites)})
    leads={'all':np.ones(len(times),bool),'days1-3':times<=origin+3*86400,'days4-7':(times>origin+3*86400)&(times<=origin+7*86400),'days8-14':(times>origin+7*86400)&(times<=origin+14*86400)}
    leads.update({'day:'+str(d):(times>origin+(d-1)*86400)&(times<=origin+d*86400) for d in range(1,15)})
    harms=[]
    for group,station_mask in groups.items():
        for lead,time_mask in leads.items():
            mask=common & station_mask[None,:] & time_mask[:,None]
            scores={name:metrics(np.asarray(values)[mask]-observed[mask]) for name,values in predictions.items()} if mask.any() else {}
            rows.append({'group':group,'lead':lead,'pairs':int(mask.sum()),'scores':scores,'status':'scored' if scores else 'no_common_elapsed_support'})
            for name,values in scores.items():
                for control in [*BASELINES,'free']:
                    if control!=name and control in scores and values['mae']>scores[control]['mae']:
                        harms.append({'group':group,'lead':lead,'branch':name,'control':control,'mae_increase':values['mae']-scores[control]['mae'],'pairs':int(mask.sum())})
    daily=[]
    for j,site in enumerate(sites):
        for d in range(1,15):
            sel=common[:,j]&(times>origin+(d-1)*86400)&(times<=origin+d*86400)
            if sel.sum()>=48:
                ob=float(observed[sel,j].mean())
                daily.append({'site':site,'day':d,'n':int(sel.sum()),'observed':ob,'absolute_error':{k:abs(float(np.asarray(v)[sel,j].mean())-ob) for k,v in predictions.items()}})
    return {'common_pairs':int(common.sum()),'common_mask_sha256':hashlib.sha256(common.astype('u1').tobytes()).hexdigest(),'pending_targets':int(np.count_nonzero(times>cutoff)),'panels':rows,'daily_means':daily,'harms':harms},common
