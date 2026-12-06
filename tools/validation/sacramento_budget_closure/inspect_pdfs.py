"""Inspect source labels and coverage before admitting an operations time series."""
import json
from pathlib import Path
import re
from pypdf import PdfReader

HERE=Path(__file__).resolve().parent
output=HERE/'evidence'
result={}
for name in ('natomas_riverside','natomas_pritchard','natomas_sankey','natomas_elkhorn'):
    reader=PdfReader(output/'raw'/(name+'.pdf'))
    texts=[page.extract_text() for page in reader.pages]
    (output/(name+'.txt')).write_text('\n\f\n'.join(texts),encoding='utf-8')
    dates=[d for text in texts for d in re.findall(r'\b\d{1,2}/\d{1,2}/\d{2,4}\s+\d{1,2}:\d{2}\s*[AP]M',text)]
    result[name]={'pages':len(texts),'first_page':texts[0],'last_page':texts[-1],
                  'timestamp_tokens':len(dates),'last_timestamp_token':dates[-1] if dates else None,
                  'time_zone_tokens':sorted({token for text in texts for token in re.findall(r'\b(?:PST|PDT|UTC|GMT|Pacific)\b',text)})}
(output/'pdf-metadata-inspection.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:{x:v[x] for x in ('pages','timestamp_tokens','last_timestamp_token','time_zone_tokens')} for k,v in result.items()},indent=2))
