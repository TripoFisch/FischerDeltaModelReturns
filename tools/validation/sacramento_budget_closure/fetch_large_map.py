"""Retain full oversized raw map on compute; publish only inspected compact derivatives."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from urllib.request import urlopen

out=Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=False)
url='https://natomaswater.com/wp-content/uploads/2026/06/NCMWC_Field_Map_Final_update2024.pdf'
receipt={'url':url,'retrieved_at_utc':datetime.now(timezone.utc).isoformat(),
    'reason':'Initial public-evidence request preserved only 7.9 MB; full map is needed to verify station locations. Raw remains on research host.'}
try:
    with urlopen(url,timeout=30) as response:
        raw=response.read(100_000_001)
        receipt.update(status=response.status,content_length=response.headers.get('Content-Length'))
    path=out/'natomas_field_map.pdf'
    path.write_bytes(raw)
    receipt.update(path=path.name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    if len(raw)>100_000_000:
        receipt['error']='100 MB acquisition ceiling reached; incomplete'
except Exception as exc:
    receipt['error']=type(exc).__name__+': '+str(exc)
(out/'manifest.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
