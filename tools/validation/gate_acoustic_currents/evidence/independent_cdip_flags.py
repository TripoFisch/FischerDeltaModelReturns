"""Independent standard-library CDIP quality/time audit; never reads currents."""
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
import argparse,hashlib,json,re,xml.etree.ElementTree as ET


def main():
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    ascii_path=a.root/'acm.ascii';das_path=a.root/'realtime.das';lines=ascii_path.read_text().splitlines();das=das_path.read_text()
    def one(name):
        matches=[i for i,line in enumerate(lines) if re.fullmatch(name+r'\[\d+\]',line)]
        assert len(matches)==1
        i=matches[0];n=int(re.search(r'\[(\d+)\]',lines[i]).group(1));values=list(map(int,lines[i+1].split(',')));assert len(values)==n;return values
    times=one('acmTime');primary=one('acmFlagPrimary');secondary=one('acmFlagSecondary')
    start=lines.index(f'acmTimeBounds[{len(times)}][2]');bounds=[]
    for j in range(len(times)):
        label,lo,hi=lines[start+1+j].split(',');assert label==f'[{j}]';bounds.append((int(lo),int(hi)))
    assert len(times)==len(primary)==len(secondary)==len(bounds) and all(times[j]<times[j+1] for j in range(len(times)-1))
    valid=[i for i,(lo,hi) in enumerate(bounds) if 1795219200<=lo<hi<=1796428800]
    def counts(values,chosen):return {str(k):v for k,v in sorted(Counter(values[i] for i in chosen).items())}
    metadata={}
    for name in ['acmFlagPrimary','acmFlagSecondary']:
        block=re.search(r'\b'+name+r'\s*\{(.*?)\}',das,re.S).group(1)
        values=list(map(int,re.search(r'flag_values\s+([^;]+)',block).group(1).split(',')))
        meanings=re.search(r'flag_meanings\s+"([^"]+)"',block).group(1).split();assert len(values)==len(meanings)
        metadata[name]=dict(zip(map(str,values),meanings))
    assert metadata['acmFlagPrimary']['4']=='bad' and metadata['acmFlagSecondary']['1']=='sensor_issues'
    catalog=a.root/'archive-catalog.xml';archive=[e.attrib['urlPath'] for e in ET.parse(catalog).getroot().iter() if e.tag.endswith('dataset') and 'urlPath' in e.attrib]
    result={'success':True,'independence':'Standard-library parser of original ASCII and DAS; no producer imports, no current speed/direction extraction or model scores.','inputs':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [ascii_path,das_path,catalog]},'records':len(times),'full_primary':counts(primary,range(len(times))),'full_secondary':counts(secondary,range(len(times))),'window_intervals':len(valid),'window_primary':counts(primary,valid),'window_secondary':counts(secondary,valid),'window_duration_seconds':dict(Counter(hi-lo for i,(lo,hi) in enumerate(bounds) if i in set(valid))),'good_primary_count':sum(primary[i]==1 for i in valid),'good_or_not_evaluated_count':sum(primary[i] in [1,2] for i in valid),'flag_meanings':metadata,'first_last_utc':[datetime.fromtimestamp(times[i],timezone.utc).isoformat() for i in [0,-1]],'archive_catalog_paths':archive,'d30_present_in_retained_catalog':any('_d30.nc' in p for p in archive),'conclusion':'No eligible acoustic intervals for the declared primary or secondary panel. Archive availability has only been inventoried from retained catalog; no new source acquired or silently substituted.'}
    a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['flag_meanings','archive_catalog_paths']}))


if __name__=='__main__':main()
