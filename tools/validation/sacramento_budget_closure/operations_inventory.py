"""Inventory provider PDFs without inventing a timezone or an outlet hydrograph."""
from __future__ import annotations
from collections import Counter
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import re

LINE = re.compile(r'^(\d{1,2}/\d{1,2}/\d{2})\s+(\d{1,2}:\d{2}\s*[AP]M)\s+(.+)$')


def parse_rows(text, meter_count):
    if not isinstance(meter_count,int) or meter_count<=0:
        raise ValueError('Positive integer meter count required')
    rows, rejected = [], []
    for line_no,line in enumerate(text.splitlines(),1):
        match = LINE.match(line.strip())
        if not match:
            continue
        clock = datetime.strptime(match[1]+' '+match[2],'%m/%d/%y %I:%M %p')
        fields = match[3].split()
        if len(fields)!=2*meter_count:
            rejected.append({'line':line_no,'timestamp':clock.isoformat(),'reason':'meter_column_count','raw':line})
            continue
        try:
            values = list(map(float,fields))
        except ValueError:
            rejected.append({'line':line_no,'timestamp':clock.isoformat(),'reason':'nonnumeric_meter_value','raw':line})
            continue
        if not all(math.isfinite(value) for value in values):
            rejected.append({'line':line_no,'timestamp':clock.isoformat(),'reason':'nonfinite_meter_value','raw':line})
            continue
        rows.append({'local_label':clock.isoformat(),'cfs':values[::2],'totalizer_acre_feet':values[1::2]})
    return rows,rejected


def inventory(folder):
    folder=Path(folder)
    result={}
    for name, meters in [('natomas_riverside',1),('natomas_pritchard',3),('natomas_sankey',5)]:
        source=folder/(name+'.txt')
        rows,rejected=parse_rows(source.read_text(encoding='utf-8'),meters)
        counts=Counter(row['local_label'] for row in rows)
        unique=sorted(counts)
        gaps=[(a,b,(datetime.fromisoformat(b)-datetime.fromisoformat(a)).total_seconds()/3600)
              for a,b in zip(unique,unique[1:]) if (datetime.fromisoformat(b)-datetime.fromisoformat(a)).total_seconds()!=3600]
        result[name]={'text_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'meter_count':meters,
            'row_count':len(rows),'rejected_count':len(rejected),'rejected':rejected,
            'first_local_label':unique[0],'last_local_label':unique[-1],
            'duplicate_local_labels':{k:v for k,v in counts.items() if v>1},'nonhourly_label_gaps':gaps,
            'totalizer_distinct_values_per_meter':[len({r['totalizer_acre_feet'][i] for r in rows}) for i in range(meters)],
            'negative_cfs_rows':sum(any(q<0 for q in r['cfs']) for r in rows),
            'eligible_for_exact_mask_attribution':False,
            'failed_gates':['No explicit PST/PDT/UTC clock or measurement averaging semantics in inspected PDF text',
                'Source ends November 25, before both November original masks end December 1',
                'Diversion is an exterior withdrawal only after exact location/control-volume mapping; it is not a measured return',
                'Raw operator records are explicitly unreviewed; totalizer fields and rates require separate quality checks'],
            'interpretation':'Column alternation is flow CFS then accumulated AC/FT for each meter; never sum totalizer columns as flows.'}
    (folder/'operations-inventory.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    import sys
    inventory(sys.argv[1])
