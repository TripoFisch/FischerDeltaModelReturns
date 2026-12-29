"""Public current survey inventory. Never requests velocity here."""
from datetime import datetime,timedelta
from pathlib import Path
import json
from download import BASE,get,inspect

GROUPS = ("SFB12","CLR22","PUG15","LIS10")
RESERVED = {"SFB1201","PUG1501"}


def main():
    Path("raw").mkdir(exist_ok=True)
    info = get("survey.json",BASE+"mdapi/prod/webapi/stations.json?type=surveycurrents")
    schedule = {}
    rows = []
    for group in GROUPS:
        count = scanned = 0
        for site in sorted(info["stations"],key=lambda s:s["id"]):
            tag = site["id"]
            if not tag.startswith(group) or not site.get("retrieved") or not site.get("deployed"):
                continue
            first = datetime.fromisoformat(site["deployed"])
            if (datetime.fromisoformat(site["retrieved"])-first).days<43:
                continue
            if tag in RESERVED:
                rows.append(dict(site=tag,status="previous use"))
                continue
            if count==2 or scanned>=4:
                break
            scanned+=1
            url = BASE+"mdapi/prod/webapi/stations/"+tag+".json?expand=bins,deployments"
            m = get(tag+".json",url)
            reason = inspect(tag,m)
            row = dict(site=tag,status=reason,name=site["name"])
            rows.append(row)
            if reason=="eligible":
                a = m["stations"][0]
                bins = len(a["bins"]["bins"])
                r = a["deployments"]
                lo = datetime.fromisoformat(r["first_good_data"])
                hi = datetime.fromisoformat(r["last_good_data"])
                start = lo.replace(hour=0,minute=0,second=0,microsecond=0)+timedelta(days=1)
                row.update(bins=bins,first=str(lo),last=str(hi),begin=start.date().isoformat())
                if bins>60:
                    row.update(status="instrument too large")
                elif start+timedelta(days=42)>hi:
                    row.update(status="less than 42 full days")
                else:
                    schedule[tag] = row["begin"]
                    count+=1
            print(row,flush=True)
    Path("screen.json").write_text(json.dumps(dict(survey=len(info["stations"]),rows=rows,
                                             schedule=schedule),indent=2)+"\n")


if __name__=="__main__":
    main()
