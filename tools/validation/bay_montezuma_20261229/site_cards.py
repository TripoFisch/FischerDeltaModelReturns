"""Five western/marsh sites in the published 2026 monitoring table. Metadata only."""
from urllib.request import urlopen
from pathlib import Path
import json
import re
import os
import hashlib

NAMES=("ROR","SNC","VOL","GYS","CYG")
OUT=Path(os.environ["MC"])


def run():
    result={}
    for code in NAMES:
        url="https://cdec.water.ca.gov/dynamicapp/staMeta?station_id="+code
        p=OUT/(code+"-card.html")
        if not p.exists():
            p.write_bytes(urlopen(url,timeout=25).read())
        raw=p.read_bytes()
        html=raw.decode("utf8",errors="ignore")
        text=[" ".join(re.sub("<.*?>"," ",r).split()) for r in re.findall("<tr.*?</tr>",html,re.I|re.S)]
        print(code,len(raw))
        selected=[t[:230] for t in text if any(a in t.lower() for a in ("latitude","conduct","spc","riv stage","stage","water elevation","ec,","salin","discharge","river flow")) and len(t)<350]
        print("\n".join(selected[:13]))
        result[code]=dict(url=url,sha256=hashlib.sha256(raw).hexdigest(),sensors=selected)
    (OUT/"supplement-cards.json").write_text(json.dumps(result,indent=1))


if __name__=="__main__":
    run()
