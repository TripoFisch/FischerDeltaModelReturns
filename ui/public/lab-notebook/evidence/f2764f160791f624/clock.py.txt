"""Verify the fixed-PST boundary against civil time and the installed DSS tool."""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from fdmr_plugins.dsm2 import dss
from fdmr_runner.forecast_coverage import pst_end_after, pst_coupled_end

PST = timezone(timedelta(hours=-8))
UTC = timezone.utc
DAY = 86400
DURATION = 14*DAY


def require(ok, message):
    if not ok:
        raise ValueError(message)


def midnight(stamp):
    local = datetime.fromtimestamp(stamp,PST)
    following = local.date()+timedelta(days=1)
    return int(datetime(following.year,following.month,following.day,tzinfo=PST).timestamp())


def text(t):
    return datetime.fromtimestamp(t,UTC).isoformat().replace("+00:00","Z")


def independent_dss(tool, expected, folder):
    driver = dss.Dss(str(tool))
    path = str(folder/"quarter.dss")
    records = []
    for i,t in enumerate(sorted(expected)):
        local = datetime.fromtimestamp(t,PST)
        date = (local.date()-timedelta(days=1)).strftime("%d%b%Y").upper()
        require(local.hour==local.minute==local.second==0,"not fixed-PST midnight")
        require(dss.label(t)==(date,"2400"),"wrong DSS date")
        ident = f"/FDMR/BOUNDARY{i}/FLOW//15MIN/CLOCK/"
        values = [float(100*i+k) for k in range(8)]
        driver.write(path,ident,t-3600,values,"CFS","INST-VAL")
        # Read with an independently formatted calendar, not the writer's date function.
        check = subprocess.run([tool,"read",path,ident,date,"2400","4"],capture_output=True,
                               text=True,check=True)
        actual = [float(v) for v in check.stdout.splitlines()[1:] if v.strip()]
        require(actual==values[4:],"wrong direct DSS alignment")
        for shift in (-1,0,1):
            window,units,kind = driver.read(path,ident,t+shift*900,3)
            require(window==values[4+shift:7+shift] and units=="CFS" and kind=="INST-VAL",
                    "DSS point or units changed")
        records.append({"end":text(t),"date":date,"dss_time":"2400","direct_points":len(actual),
                        "window_checks":3})
    return records


def run(tool, folder):
    roundtrips = set()
    report = {"dss_tool_sha256":sha256(tool.read_bytes()).hexdigest(),"days":[],"rounds":[]}
    all_trials = 0
    bracket_failures = 0
    for day in ("2026-03-08","2026-11-01","2026-12-31","2028-02-29"):
        start = int(datetime.fromisoformat(day).replace(tzinfo=UTC).timestamp())
        bad_hour, old_short, strict_short, changed, tail = 0,0,0,0,[]
        for q in range(96):
            now = start+900*q
            end = now+DURATION
            old = (1+(end+28800)//DAY)*DAY-28800
            strict = pst_end_after(end)
            coupled = pst_coupled_end(now,DURATION)
            anchor = end + (-end)%3600
            bad_hour += int(old!=midnight(end))
            old_short += int(old-3600<end)
            strict_short += int(strict-3600<end)
            changed += int(coupled!=strict)
            require(strict==midnight(end) and coupled==midnight(anchor),"wrong civil boundary")
            require(coupled>anchor and coupled-3600>=end and coupled-900>=end,
                    "uncovered 14-day target")
            require(coupled==pst_coupled_end(now+899,DURATION),"subcycle shift")
            roundtrips.update([strict,coupled])
            tail.append((coupled-end)//60)
            all_trials+=1
        report["days"].append(dict(day=day,starts=96,prior_clock_errors=bad_hour,
            prior_missing_last_hourly_bracket=old_short,strict_only_missing_bracket=strict_short,
            added_brackets=changed,earliest_extra_minutes=min(tail),largest_extra_minutes=max(tail)))
        for hour,minute in [(6,20),(18,20),(7,0),(7,15),(7,45),(8,0),(15,59),(16,0),(23,59)]:
            launch = start+hour*3600+minute*60
            origin = launch-launch%900
            cutoff = pst_coupled_end(launch,DURATION)
            bracket = origin+DURATION+(-origin)%3600
            previous = (1+(origin+DURATION+28800)//DAY)*DAY-28800
            require(cutoff>bracket,"trial missing last hourly bracket")
            report["rounds"].append({"launch":text(launch),"first_target":text(origin+900),
                "target":text(origin+DURATION),"last_hour_needed":text(bracket),
                "old_exclusive":text(previous),"exclusive":text(cutoff),
                "archive_hours_change":(cutoff-previous)//3600})
            for delay in (0,1800,5400,10800):
                actual = launch+delay
                first = (actual//3600 + 1)*3600
                # The publication clock qualifies a prediction. It cannot move the forecast target.
                require(origin+900<=origin+DURATION and first>actual,"eligible forecast clock")
                require(first<=bracket<cutoff,"unavailable representable interval")
                bracket_failures+=int(actual+DURATION>=cutoff)
    report["quarter_starts"]=all_trials
    report["delayed_windows"]=4*len(report["rounds"])
    report["if_shifted_to_creation_unsupported"]=bracket_failures
    report["stored_clocks"]=independent_dss(tool,roundtrips,folder)
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("dsstool",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    with TemporaryDirectory() as private:
        result = run(args.dsstool,Path(private))
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(result["quarter_starts"],len(result["stored_clocks"]),result["days"][0])
