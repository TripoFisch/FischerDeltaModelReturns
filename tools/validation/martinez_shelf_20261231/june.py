"""Observed station water levels for the single header day, on the MSL datum."""
from pathlib import Path
from urllib.parse import urlencode
import json
import sys
from catalog import API,sample


if __name__=="__main__":
    folder=Path(sys.argv[1])
    receipts={}
    for product in ("water_level","hourly_height"):
        params=dict(station="9415102",product=product,begin_date="20260620",end_date="20260620",
                    datum="MSL",time_zone="gmt",format="json",units="metric",application="SturgeonBay")
        url=API+"api/prod/datagetter?"+urlencode(params)
        try:
            receipts[product]=sample(folder/(product+".json"),url)
            print(product,receipts[product]["bytes"],flush=True)
            break
        except (ValueError,OSError) as ex:
            print(product,type(ex).__name__,str(ex)[:130],flush=True)
    with (folder/"observed.json").open("x") as fp:
        json.dump(receipts,fp,indent=2)
