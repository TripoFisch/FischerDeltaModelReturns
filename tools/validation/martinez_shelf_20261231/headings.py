"""Read short instrument-status slices to check the orientation, independent of currents."""
from pathlib import Path
from urllib.parse import urlencode
import json
import sys
from catalog import API,sample


if __name__=="__main__":
    folder=Path(sys.argv[1])
    receipts={}
    for day in ("20261230","20261210","20261101","20261001","20260901","20260801","20260701"):
        params=dict(station="s06010",product="currents_header",begin_date=day,range=2,
                    time_zone="gmt",format="json",units="metric",application="SturgeonBay")
        url=API+"api/prod/datagetter?"+urlencode(params)
        key="short"+day
        try:
            receipts[key]=sample(folder/(key+".json"),url)
            print(key,receipts[key]["bytes"],flush=True)
        except (ValueError,OSError) as ex:
            print(key,type(ex).__name__,str(ex)[:130],flush=True)
    with (folder/"orientation.json").open("x") as fp:
        json.dump(receipts,fp,indent=2)
