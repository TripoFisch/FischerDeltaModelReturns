"""Read-only future verification capture; stdout JSON, no runner writes."""
import json
import sqlite3
import time
SITES=('OBI','MDM','PPT','PCT','CSE','EMM','ANH','JER')
origin=1796526000;end=1797667200;captured=int(time.time())
db=sqlite3.connect('file:/srv/fdmr-data/store/fdmr.sqlite?mode=ro',uri=True)
db.execute('PRAGMA query_only=ON');db.execute('BEGIN')
out={'origin':origin,'capture_at':captured,'requested_end':end,'sites':{}}
for site in SITES:
    meta=db.execute("SELECT id,unit FROM series WHERE source='cdec' AND site=? AND parameter='specific_conductance'",(site,)).fetchone()
    if meta:
        rows=list(db.execute('SELECT t,value,qualifier,fetched_at FROM obs WHERE series_id=? AND t>? AND t<=? ORDER BY t',(meta[0],origin,min(end,captured))))
        out['sites'][site]={'unit':meta[1],'rows':rows}
    else:out['sites'][site]={'unit':None,'rows':[],'status':'missing_series'}
db.close();print(json.dumps(out,indent=2,allow_nan=False))
