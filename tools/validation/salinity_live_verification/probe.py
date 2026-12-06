"""One bounded, retained check of CDEC's elapsed minute endpoint."""
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

started = int(time.time())
url = 'https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?' + urllib.parse.urlencode({
    'Stations': 'OBI,MDM,PPT,PCT,CSE,EMM,ANH,JER', 'SensorNums': '100',
    'dur_code': 'E', 'Start': '2026-12-05 19:00', 'End': '2026-12-05 19:45'})
with urllib.request.urlopen(url, timeout=40) as response:
    raw = response.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError('response exceeded bound')
    status = response.status
root = Path(__file__).parent / 'probe-receipt'
root.mkdir(exist_ok=True)
(root / 'raw.json').write_bytes(raw)
rows = json.loads(raw)
receipt = {'url': url, 'started': started, 'received': int(time.time()), 'status': status,
           'rows': len(rows), 'dates': sorted(set(r['date'] for r in rows))}
(root / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt))
