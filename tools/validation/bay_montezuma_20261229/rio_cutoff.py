"""Recompute every issue-only decision from a hard-truncated CDEC response."""
import json
import numpy as np
from datetime import datetime
from rio_trigger import (HERE, DATES, METHODS, CLOCKS, SOURCES, DAY,
                         averages, clock, series, save, sha, utc)


def main():
    test=HERE/"temperature-result.json"
    record=json.loads(test.read_text())
    report=dict(source=sha(test),replays={})
    for tag,zone in CLOCKS.items():
        checks=report["replays"][tag]={}
        for site in SOURCES[:3]:
            water=series(site,record["receipts"])
            x,step,_=water
            results=record["clocks"][tag][site]
            verified=checks[site]={}
            for c in DATES:
                issue,end=clock(c)
                sub={k:v for k,v in x.items() if k<issue}
                assert sub and max(sub)<issue
                raw=averages(sub,step,zone,False)
                # Reconstruct issue-only values without invoking the verification path.
                history={k:v for k,v in raw.items() if k<=issue}
                last=max(history)
                verified[c]=dict(latest=utc(max(sub)),issue=utc(issue),observations=len(sub),
                                 last_complete_day=utc(last),events={})
                assert last<=issue and issue-last<DAY
                days=[history[last-j*DAY] for j in range(6,-1,-1)]
                for method in METHODS:
                    trend=sum((j-3)*days[j] for j in range(7))/28
                    step3=(sum(days[-3:])-sum(days[-6:-3]))/9
                    temp=days.copy()
                    event=None
                    for i,t in enumerate(range(last+DAY,end+1,DAY),1):
                        if method=="last":value=days[-1]
                        elif method=="trend":value=temp[-1]+trend*(.5**((i-1)/3))
                        else:value=days[-1]+step3*min(i,3)
                        temp.append(value)
                        if t>=int(datetime(2026,8,30,tzinfo=zone).timestamp()) and np.mean(temp[-3:])<20:
                            event=t
                            break
                    previous=results["forecasts"][c]["runs"][method]["crossing"]["0.0"].get("time")
                    assert previous==event
                    verified[c]["events"][method]=event
    print("All pre-issue checks matched",checks["RVB-25-E"])
    save("temperature-cutoff.json",report)


if __name__=="__main__":
    main()
