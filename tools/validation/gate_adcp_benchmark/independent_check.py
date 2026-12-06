"""Independent raw-token traversal: no decoder imports or normalized records."""
import hashlib
import itertools
import json
import sys
import zipfile
from pathlib import Path


def check(source, summary):
    expected={r['member']:r for r in summary['files']}
    receipts=[]
    for arc in sorted(source.glob('*.zip')):
        with zipfile.ZipFile(arc) as z:
            for name in sorted(z.namelist()):
                if not name.upper().endswith('.TXT'):continue
                h=hashlib.sha256();counts={'ensembles':0,'bins':0,'finite_horizontal_bins':0,'discharge_sentinel_bins':0}
                with z.open(name) as raw:
                    def lines(stream=raw,digest=h):
                        for line in stream:
                            digest.update(line)
                            yield line.split()
                    data=iter(lines())
                    initial=list(itertools.islice(data,3))
                    assert len(initial)==3
                    blanks=0
                    for leader in data:
                        if not leader:
                            blanks+=1;continue
                        if blanks==2 and len(leader)==7:
                            blanks=0;continue
                        blanks=0
                        headers=list(itertools.islice(data,5))
                        assert len(leader)==13 and len(headers)==5
                        n=int(headers[4][0]);block=list(itertools.islice(data,n))
                        assert len(block)==n and all(len(b)==13 for b in block)
                        counts['ensembles']+=1;counts['bins']+=n
                        counts['finite_horizontal_bins']+=sum(float(b[3])!=-32768 and float(b[4])!=-32768 for b in block)
                        counts['discharge_sentinel_bins']+=sum(float(b[12])==2147483647 for b in block)
                prior=expected[name]
                assert prior['sha256']==h.hexdigest(),name
                for key,val in counts.items():assert prior['counts'][key]==val,(name,key,val,prior['counts'][key])
                receipts.append({'member':name,'sha256':h.hexdigest(),**counts})
    assert len(receipts)==59
    return {'passed':True,'files':receipts,'scope':'Independent source-byte hashes, ensemble/bin boundaries, horizontal valid counts and discharge missingness; no producer imports.'}


if __name__=='__main__':
    source,out=map(Path,sys.argv[1:])
    result=check(source,json.loads((out/'parsed-summary.json').read_text()))
    (out/'independent-check.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Independent traversal passed for',len(result['files']),'files')
