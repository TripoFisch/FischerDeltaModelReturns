"""Cross-check June support using the published low-water datum over a two-day window."""
from pathlib import Path
from urllib.parse import urlencode
from urllib.error import HTTPError
import json
import sys
from catalog import API,sample


if __name__=="__main__":
    folder=Path(sys.argv[1])
    receipt={}
    for key in ("water_level","hourly_height"):
        params=dict(product=key,station="9415102",begin_date="20260619",end_date="20260620",
                    datum="MLLW",time_zone="gmt",format="json",units="metric",application="SturgeonBay")
        try:
            receipt[key]=sample(folder/(key+"_mllw.json"),API+"api/prod/datagetter?"+urlencode(params))
            print(key,receipt[key]["bytes"],flush=True)
            break
        except HTTPError as e:
            print(e.code,e.read(180),flush=True)
        except (ValueError,OSError) as e:
            print(key,type(e).__name__,str(e)[:130],flush=True)
    with (folder/"low_water.json").open("x") as fp:
        json.dump(receipt,fp,indent=2)
