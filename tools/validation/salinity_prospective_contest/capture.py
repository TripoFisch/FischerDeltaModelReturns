"""Read-only live receipt/prediction capture. JSON stdout, no runner mutations."""
import argparse
import hashlib
import json
import sqlite3
import time
import zlib
from pathlib import Path

SITES=('OBI','MDM','PPT','PCT','CLL','EMM','ANH','JER')

def read_only(path):
    db=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)
    db.row_factory=sqlite3.Row
    db.execute('PRAGMA query_only=ON');db.execute('BEGIN')
    return db

def capture(ledger,store):
    started=int(time.time());db=read_only(ledger)
    issue=db.execute("SELECT MAX(cycle) FROM publication_receipts WHERE kind IN ('live','live:ours') GROUP BY cycle HAVING COUNT(DISTINCT kind)=2 ORDER BY cycle DESC LIMIT 1").fetchone()[0]
    points=[dict(r) for r in db.execute("SELECT * FROM points WHERE reach='delta' AND source='cdec' AND parameter='specific_conductance' AND field='ec'") if r['site'] in SITES]
    ids={r['id'] for r in points}
    cycles=[]
    for row in db.execute("SELECT c.*,r.published FROM cycles c JOIN publication_receipts r USING(cycle,kind) WHERE cycle=? AND kind IN ('live','live:ours')",(issue,)):
        row=dict(row);row['made']=json.loads(zlib.decompress(bytes.fromhex(row['made'])))
        cycles.append(row)
    predictions=[dict(r) for r in db.execute("SELECT * FROM predictions WHERE cycle=? AND kind IN ('live','live:ours') ORDER BY kind,point,t",(issue,)) if r['point'] in ids]
    snapshots=[dict(r) for r in db.execute("SELECT * FROM baseline_snapshots WHERE cycle=? AND kind IN ('live','live:ours')",(issue,)) if r['point'] in ids]
    for row in snapshots:
        row['state']=json.loads(row['state'])
        payload=zlib.decompress(bytes.fromhex(row['state']['history_zlib_hex']))
        if hashlib.sha256(payload).hexdigest()!=row['state']['history_sha256']:raise ValueError('history digest mismatch')
        row['history']=json.loads(payload)
    db.close();obs=read_only(store)
    observations={site:[list(r) for r in obs.execute("SELECT o.t,o.value,o.qualifier,o.fetched_at FROM obs o JOIN series s ON s.id=o.series_id WHERE s.source='cdec' AND s.site=? AND s.parameter='specific_conductance' AND o.t>=? AND o.t<=? ORDER BY o.t",(site,issue-26*3600,started))] for site in SITES}
    units={site:obs.execute("SELECT unit FROM series WHERE source='cdec' AND site=? AND parameter='specific_conductance'",(site,)).fetchone()[0] for site in SITES}
    obs.close()
    return {'schema':1,'capture_started':started,'capture_completed':int(time.time()),'issue':issue,'points':points,'cycles':cycles,'predictions':predictions,'baseline_snapshots':snapshots,'verification_available_at_capture':observations,'units':units,'scope':'Already activated issue copied before future targets. Baseline snapshots retain actual original availability. Read-only transaction; no writes or migrations on runner.'}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--ledger',default='/srv/fdmr-data/store/ledger/sf-bay-delta.sqlite');p.add_argument('--store',default='/srv/fdmr-data/store/fdmr.sqlite');a=p.parse_args()
    print(json.dumps(capture(a.ledger,a.store),indent=2,allow_nan=False))
