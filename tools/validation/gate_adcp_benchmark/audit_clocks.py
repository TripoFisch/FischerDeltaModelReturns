"""Raw segment clock/duplicate audit independent of normalized decoder."""
import hashlib
import itertools
import json
import sys
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path


def run(source,out):
    result=[]
    global_records={};cross_file_pairs=Counter();cross_examples=[]
    for arc in sorted(source.glob('*.zip')):
        with zipfile.ZipFile(arc) as archive:
            for name in sorted(archive.namelist()):
                if not name.upper().endswith('.TXT'):continue
                seen_clock=Counter();seen_records=Counter();steps=Counter();sections=[];examples=[]
                previous=None;count=0;blanks=0;previous_q=None;clock_elapsed_max=0.;q_residuals=[];elapsed_steps=Counter();previous_elapsed=None;elapsed_examples=[]
                with archive.open(name) as f:
                    list(itertools.islice(f,3));section=1
                    for raw in f:
                        leader=raw.split()
                        if not leader:
                            blanks+=1;continue
                        if blanks==2 and len(leader)==7:
                            section+=1;blanks=0;previous_q=None;previous_elapsed=None;continue
                        blanks=0
                        headers=list(itertools.islice(f,5));nbins=int(headers[4].split()[0])
                        bins=list(itertools.islice(f,nbins));assert len(bins)==nbins
                        v=list(map(int,leader[:9]));t=datetime(2000+v[0],*v[1:6],v[6]*10000)
                        if not sections or sections[-1]['section']!=section:
                            first_clock=t;first_elapsed=float(headers[1].split()[1])
                            sections.append({'section':section,'first_clock':t.isoformat(),'first_sequence':v[7],'first_elapsed_s':first_elapsed,'count':0})
                        sections[-1].update(last_clock=t.isoformat(),last_sequence=v[7]);sections[-1]['count']+=1
                        q=[float(x) for x in headers[3].split()]
                        sections[-1]['last_discharge_row_raw']=q
                        elapsed=float(headers[1].split()[1])
                        disagreement=(t-first_clock).total_seconds()-(elapsed-first_elapsed)
                        clock_elapsed_max=max(clock_elapsed_max,abs(disagreement))
                        sections[-1].update(last_elapsed_s=elapsed,clock_span_s=(t-first_clock).total_seconds(),elapsed_span_s=elapsed-first_elapsed,end_anchor_disagreement_s=disagreement)
                        if previous_elapsed is not None:
                            es=round(elapsed-previous_elapsed,2);elapsed_steps[str(es)]+=1
                            if es<0 and len(elapsed_examples)<8:elapsed_examples.append({'clock':t.isoformat(),'sequence':v[7],'prior_elapsed_s':previous_elapsed,'elapsed_s':elapsed,'step_s':es})
                        previous_elapsed=elapsed
                        valid_q=[float(b.split()[12]) for b in bins if float(b.split()[12])!=2147483647]
                        if previous_q is not None and valid_q and q[0]!=2147483647 and previous_q!=2147483647:
                            q_residuals.append(sum(valid_q)-(q[0]-previous_q))
                        previous_q=q[0]
                        key=t.isoformat();seen_clock[key]+=1
                        digest=hashlib.sha256(raw+b''.join(headers)+b''.join(bins)).hexdigest();seen_records[digest]+=1
                        if digest in global_records and global_records[digest]!=name:
                            pair=global_records[digest]+' => '+name;cross_file_pairs[pair]+=1
                            if len(cross_examples)<6:cross_examples.append({'first_file':global_records[digest],'duplicate_file':name,'clock':key,'sequence':v[7],'ensemble_sha256':digest})
                        else:global_records[digest]=name
                        if previous is not None:
                            step=round((t-previous).total_seconds(),2);steps[str(step)]+=1
                        previous=t;count+=1
                        if count<=12:examples.append({'clock':key,'sequence':v[7],'averaged':v[8],'elapsed_seconds':float(headers[1].split()[1])})
                result.append({'member':name,'ensembles':count,'distinct_clocks':len(seen_clock),
                               'duplicate_clock_records':sum(n-1 for n in seen_clock.values()),
                               'exact_duplicate_ensemble_records':sum(n-1 for n in seen_records.values()),
                               'maximum_clock_vs_elapsed_disagreement_s':clock_elapsed_max,
                               'elapsed_step_seconds_histogram':dict(elapsed_steps),'elapsed_reversal_examples':elapsed_examples,
                               'bin_sum_minus_middle_row_increment':{'n':len(q_residuals),'mean_absolute':sum(map(abs,q_residuals))/len(q_residuals) if q_residuals else None,'max_absolute':max(map(abs,q_residuals)) if q_residuals else None},
                               'step_seconds_histogram':dict(steps),'sections':sections,'first_12_headers':examples})
    (out/'raw-clock-audit.json').write_text(json.dumps({'files':result,'cross_file_exact_duplicate_counts':dict(cross_file_pairs),'cross_file_duplicate_examples':cross_examples},indent=2)+'\n')


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
