"""Bounded, failure-preserving primary-source and archive acquisition."""
import hashlib
import json
import sys
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

LIMIT=8_000_000

def fetch(url, directory, name, method='GET'):
    row={'url':url,'retrieved_utc':datetime.now(UTC).isoformat(),'method':method,'file':name}
    try:
        req=urllib.request.Request(url,method=method,headers={'User-Agent':'FDMR research source availability audit'})
        with urllib.request.urlopen(req,timeout=45) as r:
            row.update(status=r.status, final_url=r.url, headers=dict(r.headers))
            data=r.read(LIMIT+1)
        if len(data)>LIMIT:
            raise ValueError('response exceeds frozen 8MB cap')
    except urllib.error.HTTPError as error:
        row.update(status=error.code,error=str(error),headers=dict(error.headers))
        data=error.read(LIMIT+1)[:LIMIT]
    except Exception as error:  # noqa: BLE001 - preserve bounded acquisition failures, including TLS and timeouts.
        row.update(error=f'{type(error).__name__}: {error}')
        data=b''
    (directory/name).write_bytes(data)
    row.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    return row


if __name__=='__main__':
    directory=Path(sys.argv[1]);directory.mkdir(parents=True,exist_ok=True)
    requests=json.loads(Path(sys.argv[2]).read_text())
    receipts=[]
    for item in requests:
        receipts.append(fetch(item['url'],directory,item['file'],item.get('method','GET')))
        (directory/'receipts.json').write_text(json.dumps(receipts,indent=2)+'\n')
        print(json.dumps(receipts[-1]),flush=True)
