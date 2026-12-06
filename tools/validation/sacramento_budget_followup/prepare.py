"""Copy immutable original native curves, with hashes, into compact research input."""
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

ROOT=Path('/srv/fdmr-compute/research/sacramento-followup-20261206x')
OLD=Path('/srv/fdmr-compute/research/budget-salinity-20261204d/measurement-analysis-source')
APRIL=Path('/srv/fdmr-compute/research/river-budget-20261204/jobs/c1b85709f176da6009d287d28f295c7651ef9d02f70bf707d29d976ba7788ec9/input/inputs/data')
BYPASS=Path('/srv/fdmr-compute/research/sacramento-bypass-20261204/observations')
ATTR=Path('/srv/fdmr-compute/research/river-salinity-20261204b/attribution-observations')

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m

def main():
    dest=ROOT/'prepared.json.gz'
    if dest.exists():raise FileExistsError('Retain original prepared inputs')
    a=load('followup_attribution',OLD/'tools/validation/river_budget_attribution/run.py')
    original,oq,ah=a.bypass.original_april(APRIL)
    raw,bm=a.bypass.load_raw(BYPASS);extra,am=a.bypass.load_raw(ATTR)
    plan=json.loads((ROOT/'source/plan.json').read_text());periods={};quality={}
    for period,(start,end) in plan['flow_periods'].items():
        start,end=[a.bypass.epoch(t+'T08:00:00Z') for t in (start,end)]
        s,q=(original,oq) if period=='april' else a.causal.raw_period(raw,period,start,end)
        s=dict(s);q=dict(q)
        for site in ('CDR','RCS','FWB'):
            s[site],q[site]=a.bypass.source_series(raw.get(period+':'+site,[]),'cdec',site,start,end)
        s['BSL'],q['BSL']=a.bypass.source_series(extra.get(period+':BSL:20',[]),'cdec','BSL',start,end)
        periods[period]={k:{'times':v.times.tolist(),'values':[float(x) if math.isfinite(x) else None for x in v.values],
                            'max_gap_s':v.max_gap_s} for k,v in s.items()}
        quality[period]=q
    paths=[OLD/'tools/validation'/p for p in ('river_budget/ledger.py','river_budget/run.py','river_operations/bypass.py','river_causal/run.py','river_budget_attribution/run.py')]
    data={'periods':periods,'source_quality':quality,'april_source_sha256':ah,'bypass_manifest':bm,'attribution_manifest':am,
          'reader_sources':{str(p):sha(p) for p in paths},'input_paths':{'april':str(APRIL),'bypass':str(BYPASS),'attribution':str(ATTR)},'prepared_code_sha256':sha(__file__)}
    dest.write_bytes(gzip.compress(json.dumps(data,separators=(',',':'),allow_nan=False).encode(),mtime=0))
    print(json.dumps({'prepared_sha256':sha(dest),'bytes':dest.stat().st_size,'native_sources':{p:len(s) for p,s in periods.items()}}))

if __name__=='__main__':main()
