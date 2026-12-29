"""Public metadata only. No current observation and no private database."""
from pathlib import Path
import json
import re

from tp_map_sources import collect,WORK
from tp_map_points import html
from marsh import sha,HERE

STATIONS=("DBI","DBD")
SOURCES={k:"https://cdec.water.ca.gov/dynamicapp/staMeta?station_id="+k for k in STATIONS}
SOURCES.update(indian="https://filelib.wildlife.ca.gov/Public/OSPR/WebMapping/ACP/dfg_ospr_acp2/pdfs/sensitive_sites/2-922-A.pdf")


def run():
    collect(SOURCES,"discovery-gauge-sources.json")
    ids=html(WORK/"stations.bin")
    for k in STATIONS:
        path=WORK/(k+".bin")
        if not path.exists():continue
        row=html(path)
        print(k,row[row.find("Station ID"):row.find("Station ID")+1250])
        code=ids.find(k+"C1")
        if code>=0:print(ids[code:code+155])


if __name__=="__main__":run()
