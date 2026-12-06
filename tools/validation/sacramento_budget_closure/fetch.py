"""Bounded public evidence acquisition; retain failures and exact provider bytes."""
from __future__ import annotations
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

SOURCES = {
    'natomas_sb88': 'https://natomaswater.com/sb-88-compliance/',
    'natomas_riverside': 'https://natomaswater.com/wp-content/uploads/2026/11/RiversideSB88-2026-nov25.pdf',
    'natomas_pritchard': 'https://natomaswater.com/wp-content/uploads/2026/11/PritchardPDBSB88-2026-nov25.pdf',
    'natomas_sankey': 'https://natomaswater.com/wp-content/uploads/2026/11/SankeySB88-2026-nov25.pdf',
    'natomas_elkhorn': 'https://natomaswater.com/wp-content/uploads/2023/05/ElkhornSB88-2023.pdf',
    'natomas_documents': 'https://natomaswater.com/documents-links/',
    'rd1000_plants': 'https://rd1000.specialdistrict.org/interior-drainage-system-pumping-plants',
    'rd1000_plant2': 'https://rd1000.specialdistrict.org/plant-2',
    'sutter_mutual_flows': 'https://www.suttermutualwatercompany.org/water-storage-and-flows',
    'sutter_mutual_compliance': 'https://www.suttermutualwatercompany.org/compliance',
    'sutter_extension': 'https://sutterewd.com/',
    'sbfca_2012_datum': 'https://sutterbutteflood.org/admin/upload/PBI_2012c-FRWLP-Design-WS-Profiles-Addendum-1_072012.pdf',
    'dwr_bathymetry47': 'https://gis.water.ca.gov/arcgis/rest/services/Elevation/i06_SingleBeam_Bathymetry/MapServer/47?f=pjson',
    'dwr_highwater_layers': 'https://ferix.water.ca.gov/arcgis/rest/services/FERIX/HighWaterStaking/MapServer/layers?f=pjson',
}
for station in ('SBC', 'RCO'):
    SOURCES['metadata_'+station] = 'https://cdec.water.ca.gov/dynamicapp/staMeta?station_id='+station
    for period, start, end in [('april','2026-03-01','2026-05-01'),('november','2026-10-01','2026-12-04')]:
        SOURCES[period+'_'+station] = ('https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?'
            f'Stations={station}&SensorNums=41&dur_code=D&Start={start}&End={end}')


def acquire(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    manifest = []
    for name, url in SOURCES.items():
        row = {'name':name,'url':url,'requested_at_utc':datetime.now(timezone.utc).isoformat()}
        raw = b''
        try:
            response = urlopen(Request(url,headers={'User-Agent':'FDMR-public-science-audit/1.0'}),timeout=20)
            with response:
                row.update(status=response.status,final_url=response.url,content_type=response.headers.get('Content-Type'))
                raw = response.read(7_900_001)
                if len(raw)>7_900_000:
                    row['error'] = 'Response exceeds public-file limit; partial bytes preserved and ineligible'
        except HTTPError as exc:
            row.update(status=exc.code,error=str(exc))
            raw = exc.read(7_900_000)
        except Exception as exc:
            row['error'] = type(exc).__name__+': '+str(exc)
        if raw:
            suffix = '.pdf' if raw.startswith(b'%PDF') else '.json' if raw[:1] in (b'[',b'{') else '.html'
            path = output/(name+suffix)
            path.write_bytes(raw)
            row.update(path=path.name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        manifest.append(row)
        (output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        print(name,row.get('status'),row.get('bytes'),row.get('error',''),flush=True)
    return manifest


if __name__ == '__main__':
    acquire(sys.argv[1])
