"""Read-only input/activation inventory. Emits JSON; writes nothing on runner."""
import json
import sqlite3
import time
import zlib
from pathlib import Path

ROOT = Path('/srv/fdmr-data')
def ro(path):
    db = sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
    db.row_factory=sqlite3.Row
    db.execute('PRAGMA query_only=ON'); db.execute('BEGIN')
    return db
db=ro(ROOT/'store/ledger/sf-bay-delta.sqlite')
tables=[r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")]
out={'captured_at':int(time.time()),'tables':tables,'schema':{t:[dict(r) for r in db.execute('PRAGMA table_info('+t+')')] for t in tables},'points':[dict(r) for r in db.execute("SELECT * FROM points WHERE parameter IN ('salinity','specific_conductance')")]}
out['cycles']=[]
for row in db.execute('SELECT * FROM cycles ORDER BY cycle DESC LIMIT 10'):
    row=dict(row); raw=row['made']
    try:row['made']=json.loads(zlib.decompress(bytes.fromhex(raw)))
    except Exception:row['made_decode_failed']=True
    out['cycles'].append(row)
out['receipts']=[dict(r) for r in db.execute('SELECT * FROM publication_receipts ORDER BY cycle DESC LIMIT 20')] if 'publication_receipts' in tables else []
out['snapshot_count']=db.execute('SELECT COUNT(*) FROM baseline_snapshots').fetchone()[0] if 'baseline_snapshots' in tables else 0
db.close()
db=ro(ROOT/'store/fdmr.sqlite')
out['obs_schema']={t:[dict(r) for r in db.execute('PRAGMA table_info('+t+')')] for t in ('series','obs')}
out['EC_coverage']=[dict(r) for r in db.execute("SELECT s.source,s.site,s.unit,MIN(o.t) first,MAX(o.t) last,COUNT(*) n FROM obs o JOIN series s ON s.id=o.series_id WHERE s.parameter='specific_conductance' AND s.site IN ('OBI','MDM','PPT','PCT','CLL','EMM','ANH','JER','MRZ') GROUP BY s.id")]
db.close()
out['delta_entries']=[str(p) for p in (ROOT/'delta/sf-bay-delta').iterdir()]
print(json.dumps(out,indent=2))
