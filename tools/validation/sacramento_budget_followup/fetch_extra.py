"""Follow only the newly verified primary KLG operation channels."""
import hashlib
import json
from pathlib import Path
import sys
from datetime import datetime,timezone
from urllib.parse import urlencode
import fetch

def main(root):
    root=Path(root);here=Path(__file__).parent
    protocol=json.loads((here/'gate-protocol.json').read_text())
    sources={s:'https://cdec.water.ca.gov/dynamicapp/staMeta?station_id='+s for s in ('KNL','SSK')}
    sources['cdec_faq']='https://cdec.water.ca.gov/misc/faq.html'
    for period,(start,end) in protocol['periods'].items():
        for label,station,sensors in [('gates','KLG',protocol['gate_sensors']),('KLG_stage','KLG',[1]),('KNL_stage','KNL',[1])]:
            sources[period+'_'+label]='https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?'+urlencode({'Stations':station,'SensorNums':','.join(map(str,sensors)),'dur_code':'E','Start':start,'End':end})
    receipt={'declared_before_acquisition_utc':datetime.now(timezone.utc).isoformat(),'gate_protocol_sha256':hashlib.sha256((here/'gate-protocol.json').read_bytes()).hexdigest(),'sources':sources}
    (root/'gate-source-freeze.json').write_text(json.dumps(receipt,indent=2)+'\n')
    fetch.acquire(root/'raw-extra',sources,here)

if __name__=='__main__':main(sys.argv[1])
