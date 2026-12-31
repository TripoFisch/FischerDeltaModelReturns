"""Retrieve original single-beam survey points and current header time samples."""
import json
from pathlib import Path
import sys
from urllib.parse import urlencode

from catalog import DWR,params,header,sample


def requests(folder):
    n=json.loads((folder/"count3.json").read_bytes())["count"]
    assert 1<=n<=10000
    for i in range(0,n,1000):
        fields="OBJECTID,X,Y,Z,Date_Data_Refers_To,source"
        q=dict(params(),outFields=fields,resultOffset=i,resultRecordCount=1000,
               orderByFields="OBJECTID ASC")
        yield "soundings"+str(i),DWR+"/3/query?"+urlencode(q)
    for day in ("20260715","20260815","20260915","20261015","20261115","20261216"):
        yield "head"+day,header(day)


if __name__=="__main__":
    folder=Path(sys.argv[1])
    for trial in range(2):
        result={}
        for key,url in requests(folder):
            try:
                result[key]=sample(folder/(key+".json"),url)
                print(key,result[key]["bytes"],flush=True)
            except (ValueError,KeyError,OSError) as e:
                print(key,type(e).__name__,str(e)[:130],flush=True)
    with (folder/"survey.json").open("x") as fp:
        json.dump(result,fp,indent=2)
