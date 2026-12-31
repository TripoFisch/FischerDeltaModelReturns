"""Run historical, paired comparisons only after sealing the separate forecast."""
import argparse
from collections import Counter
from pathlib import Path

import numpy as np

from fdmr_adapters import cdec
from fdmr_runner.native import Cycle
from compare_pumps import TIMES, measured, metric, spike_flags, LIMITS
from measurements import check, save
from pump_archive import BANDS, inspect_snapshot, read
from pumps import forecast
from verify import locked


def paired(x,arms,field):
    rival,arm = arms
    valid = np.isfinite(x)
    common = valid & np.isfinite(arms[rival]) & np.isfinite(arms[arm])
    flags = spike_flags(x,LIMITS[field][-1])
    def subset(mask):
        return {k:metric((v-x)[mask]) for k,v in arms.items()}
    all_hours = subset(common)
    blocks = [subset(common & (np.arange(len(x))//24==d)) for d in range((len(x)+23)//24)]
    full = [b for b in blocks if b[arm]["samples"]>=18]
    better = sum(b[arm]["rms"]<b[rival]["rms"] for b in full)
    passes = (better>len(full)/2 and all_hours[arm]["rms"]<all_hours[rival]["rms"] and
              abs(all_hours[arm]["bias"])<abs(all_hours[rival]["bias"])) if len(full)>=4 else None
    return dict(common=int(common.sum()),valid=int(valid.sum()),full_blocks=len(full),better_blocks=better,
                all_hours=all_hours,blocks=blocks,spikes=int((flags&common).sum()),
                no_spikes=subset(common&~flags),passes=passes)


def historical(region,cycle,initial,prior,trial,destination):
    _,proof = locked(trial)
    info,records,_ = inspect_snapshot(initial)
    check(info["prior"] and info["saved_at"]==proof["initial"],"different station snapshot")
    earlier = read(prior/"source.json")
    baseline = Cycle(cycle)
    ours = Cycle(cycle/"versions/ours")
    predictions,_ = forecast(region,baseline,ours,destination.parent,TIMES)
    report = {}
    for site,p in predictions.items():
        diagnostics = {}
        series = {k:np.asarray([records[site][k].get(int(t),np.nan) for t in TIMES]) for k in BANDS}
        if site=="TRP":
            # Preserve the first receipt, even if DWR subsequently revised it.
            series = measured(prior,site,earlier)
        for name in BANDS:
            rows = [x for x in read((prior if site=="TRP" else initial)/(site+".json"))
                    if cdec.to_utc(x["date"]) in TIMES]
            diagnostics[name]=dict(accepted=int(np.isfinite(series[name]).sum()),
                flags=dict(Counter(str(x.get("dataFlag","")).strip()
                      for x in rows if x["SENSOR_NUM"]==(100 if name=="ec" else 146))))
        answer = []
        for point in p["points"]:
            metrics = {}
            for field,x in series.items():
                models = point["predictions"][field]
                result = {}
                for arm in models:
                    if arm=="reference":
                        continue
                    rival = "reference" if arm=="channels" else "channels"
                    pair = {rival:models[rival],arm:models[arm]}
                    stats = paired(x,pair,field)
                    result[arm+"_vs_"+rival] = stats
                    scores = [round(v["rms"],4) if "rms" in v else None for v in stats["all_hours"].values()]
                    print(site,point["segment"],field,arm,stats["common"],scores)
                metrics[field] = result
            answer.append(dict(segment=point["segment"],offset_m=point["entry_offset_m"],
                      mid_volume_m3=point["volume_m3"],lag_h=point["canal_travel_h"],results=metrics))
        report[site]=dict(source=p["source"],diagnostics=diagnostics,cells=answer)
    save(destination,dict(first=int(TIMES[0]),last=int(TIMES[-1]),hours=len(TIMES),
             snapshot=proof["prior"],prior_trp=earlier["sources"]["TRP"]["saved"],
             forecast_lock=proof["locked_at"],stations=report))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("region","cycle","initial","earlier","trial","new_report"):
        p.add_argument(key,type=Path)
    a=p.parse_args()
    historical(a.region,a.cycle,a.initial,a.earlier,a.trial,a.new_report)
