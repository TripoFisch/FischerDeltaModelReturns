"""Bounded primary-source acquisition; failures and original bytes are evidence."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

SOURCES = {
    **{f'cdec_{s}':f'https://cdec.water.ca.gov/dynamicapp/staMeta?station_id={s}' for s in ('FSB','CDR','RCS','FWB','BSL','TIS','KLG','LNB','SBP')},
    **{f'wdl_{s}':f'https://wdl.water.ca.gov/WaterDataLibrary/StationDetails.aspx?Station={s}&source=map' for s in ('A02945','A02925')},
    'klog_historical_method':'https://sitesreservoirproject.riptideweb.com/references/REF23/Volume%201/Ch05_Surface_H2O/cbec%202015_14-1036_KLOG_Historic_Flow_Analysis_012015.pdf',
    'usbr_boundary_method':'https://www.usbr.gov/mp/nepa/includes/documentShow.php?Doc_ID=30952',
    'natomas_sb88':'https://natomaswater.com/sb-88-compliance/',
    'natomas_sankey':'https://natomaswater.com/projects/sankey/',
    'natomas_pritchard':'https://natomaswater.com/projects/pritchard-lake/',
    'hads_stations':'https://hadsqa.ncep.noaa.gov/states/CA_dcps.shtml',
}

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def acquire(folder, sources=SOURCES, plan_dir=None):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=False)
    plan_dir=Path(plan_dir or Path(__file__).parent)
    freeze=json.loads((plan_dir/'freeze.json').read_text())
    if sha(plan_dir/'plan.json')!=freeze['plan_sha256']:
        raise ValueError('Frozen plan changed')
    (folder/'declaration.json').write_text(json.dumps({'freeze':freeze,'sources':sources,'started_utc':datetime.now(timezone.utc).isoformat(),'code_sha256':sha(__file__)},indent=2)+'\n')
    manifest=[]
    for name,url in sources.items():
        entry={'name':name,'url':url,'requested_utc':datetime.now(timezone.utc).isoformat()};raw=b''
        try:
            with urlopen(Request(url,headers={'User-Agent':'FDMR-public-budget-followup/1'}),timeout=20) as response:
                entry.update(status=response.status,final_url=response.url,content_type=response.headers.get('Content-Type'))
                raw=response.read(7_900_001)
                if len(raw)>7_900_000:entry['error']='Capped partial response; scientifically ineligible'
        except HTTPError as exc:
            entry.update(status=exc.code,error=str(exc));raw=exc.read(7_900_000)
        except Exception as exc:
            entry['error']=type(exc).__name__+': '+str(exc)
        if raw:
            suffix='.pdf' if raw.startswith(b'%PDF') else '.json' if raw[:1] in (b'[',b'{') else '.html'
            path=folder/(name+suffix);path.write_bytes(raw)
            entry.update(path=path.name,bytes=len(raw),sha256=sha(path))
        manifest.append(entry)
        (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        print(json.dumps({k:entry[k] for k in ('name','status','bytes','error') if k in entry}),flush=True)
    return manifest

if __name__=='__main__':
    acquire(sys.argv[1])
