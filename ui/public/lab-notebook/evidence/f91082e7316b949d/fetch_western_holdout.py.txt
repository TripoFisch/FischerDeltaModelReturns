"""Fetch the two western observation sets only after all predictions verify."""
from datetime import datetime
from urllib.parse import urlencode
import json
from fetch_labels import field,receipts
from marsh import HERE, CASES, MC, PACIFIC, clock, sha

SITES=("SNC","CYG")
FOLDER=MC/"western"


def verify():
    frozen=HERE/"western-frozen.json"
    records=json.loads(frozen.read_bytes())
    assert len(records)==18
    for c in CASES:
        issue,end=clock(c)
        for trial in ("base","bend","rim"):
            code=f"{c}-{trial}-frozen"
            row=records[code]
            assert row["sha256"]==sha(FOLDER/(code+".npz"))
            assert row["case"]==c and row["option"]==trial
            assert row["n"]==(end-issue)//900 and row["peak_ec_change"]<=1e-5
    return sha(frozen)


def query():
    frozen=verify()
    hashes={}
    for c in CASES:
        issue,end=clock(c)
        for dur in ("E","H"):
            fmt=lambda t:datetime.fromtimestamp(t,PACIFIC).strftime("%Y-%m-%dT%H:%M")
            q=dict(Stations=",".join(SITES),SensorNums="1,100",dur_code=dur,
                   Start=fmt(issue),End=fmt(end))
            path=FOLDER/f"{c}-check-{dur}.json"
            data=field(path,"https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"+urlencode(q,safe=","))
            assert data,path.name
            rows=json.loads(data)
            assert all(row["stationId"] in SITES and row["SENSOR_NUM"] in (1,100) and row["durCode"]==dur for row in rows)
            hashes[path.name]=sha(path)
            print(c,dur,len(rows))
    (FOLDER/"verification.json").write_text(json.dumps(dict(requests=receipts,hashes=hashes,frozen=frozen),indent=1))


if __name__=="__main__":
    query()
