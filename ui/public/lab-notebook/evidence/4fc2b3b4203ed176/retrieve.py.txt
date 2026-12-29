"""Screen the archived survey inventory without outcome information."""
from datetime import datetime, timedelta
import json
from pathlib import Path
import sys
import download


def inventory():
    download.RAW.mkdir(exist_ok=True)
    root = Path("../projected-tide")
    archive = root/"raw/survey.json"
    sha = download.sha(archive)
    assert sha == json.loads((root/"receipts.json").read_text())["survey.json"]["sha256"]
    catalog = json.loads(archive.read_bytes())["stations"]
    previous={p.name.split("-")[0] for folder in ("turn-transfer","projected-tide","current-transfer","paired-survey")
              for p in (Path("..")/folder/"raw").glob("*-0.json")}
    import csv
    with open("../modal-return/hybrid.csv") as f:
        previous.update(z["site"] for z in csv.DictReader(f))
    schedule = {}
    records = []
    for prefix,cap in (("SFB12",4),("SFB13",4),("PUG17",2),("CLR22",2),("CAB14",2),("NYH19",2)):
        count = considered = 0
        for entry in sorted(catalog,key=lambda z:z["id"]):
            if count==cap or considered>=8:
                break
            k = entry["id"]
            if not k.startswith(prefix) or k in previous:
                continue
            row = dict(site=k,name=entry["name"],status="missing dates")
            records.append(row)
            if not entry.get("retrieved") or not entry.get("deployed"):
                continue
            day = datetime.fromisoformat
            if (day(entry["retrieved"])-day(entry["deployed"])).days<43:
                row.update(status="short deployment")
                continue
            considered+=1
            data = download.get(k+".json",download.BASE+"mdapi/prod/webapi/stations/"+k+".json?expand=bins,deployments")
            status = download.inspect(k,data)
            row.update(status=status)
            if status=="eligible":
                a=data["stations"][0]
                dep=a["deployments"]
                lo=day(dep["first_good_data"])
                hi=day(dep["last_good_data"])
                t0=lo.replace(hour=0,minute=0,second=0,microsecond=0)+timedelta(days=1)
                bins=len(a["bins"]["bins"])
                row.update(start=t0.date().isoformat(),first=str(lo),last=str(hi),bins=bins)
                if bins>60:
                    row.update(status="too many bins")
                elif t0+timedelta(days=42)>hi:
                    row.update(status="short coverage")
                else:
                    schedule[k]=row["start"]
                    count+=1
            print(k,row["status"],flush=True)
    assert not set(schedule).intersection(previous)
    Path("screen.json").write_text(json.dumps(dict(sha256=sha,excluded=sorted(previous),schedule=schedule,rows=records),indent=2)+"\n")


def setup():
    download.SCHEDULE.clear()
    download.SCHEDULE.update(json.loads(Path("screen.json").read_bytes())["schedule"])


if __name__=="__main__":
    stage=sys.argv[1]
    if stage=="inventory":
        inventory()
    else:
        setup()
        if stage=="targets":
            import subprocess
            subprocess.run(["sha256sum","--quiet","-c","sealed.sha256"],check=True)
        download.main(stage)
