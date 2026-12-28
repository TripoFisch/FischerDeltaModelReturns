"""Only the latest verified gauge height up to issue, at most six hours old."""
import json
from pathlib import Path
import sqlite3
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"bay_sutter_levels_20261227"))
from sensors import sha, REFERENCE


def extract(file):
    ref=json.loads(REFERENCE.read_bytes())
    assert sha(file)==ref["observation_store_sha256"]
    issue=ref["origin"]
    items={}
    with sqlite3.connect(file.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        for site in ("SDC","FPT"):
            row=db.execute(
                "SELECT t,value,unit,qualifier,fetched_at FROM obs JOIN series ON series_id=series.id "
                "WHERE source='cdec' AND site=? AND parameter='gage_height' AND t>=? AND t<=? "
                "AND value IS NOT NULL ORDER BY t DESC LIMIT 1",(site,issue-21600,issue)).fetchone()
            assert row is None or row[2:4]==("m",None)
            items[site]=row
    assert sha(file)==ref["observation_store_sha256"]
    p=Path("forkholds.json")
    assert not p.exists()
    p.write_text(json.dumps(dict(issue=issue,records=items,database=ref["observation_store_sha256"],
                           script=sha(Path(__file__))),indent=2)+"\n")
    print(sha(p))


if __name__=="__main__":
    extract(Path(sys.argv[1]).resolve())
