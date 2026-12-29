"""Rolling 14-day forecasts. No fitted coefficient sees the verification data."""
from zipfile import ZipFile
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from acquire import RAW
from observation import stamp, checked
from usgs_read import clock, name as archive_name
from observed import layers, finite, DIRECTIONS
from windows import score, PROFILES
from lunar import astronomical

ISSUES = [str(m) for m in np.arange(np.datetime64("2021-08"), np.datetime64("2023-01"),
                                   dtype="datetime64[M]")]
SKIP = {"2022-06", "2022-09"}
STEP = 15
DAY = 96
PERIOD = 14*DAY
FREQ = {"base": (), "ellipse": ("N2",), "lunar": ("N2","Q1"),
        "compound": ("N2","Q1","MN4","MS4")}


def read_matrix(z, site):
    t = clock(z, site)
    heights = np.loadtxt(z.open(archive_name(site, "Ranges")), delimiter=",")
    use = (t >= stamp("2021-07-01")) & (t < stamp("2023-01-01"))
    for m in SKIP:
        a = stamp(m+"-01")
        use &= ~((t>=a) & (t<a+28*1440))
    assert (t[use] % STEP == 0).all()

    def part(k):
        with z.open(archive_name(site, k)) as fp:
            rows = [line for i,line in enumerate(fp) if use[i]]
        assert len(rows) == use.sum()
        return np.loadtxt(rows, delimiter=",")

    d = part("Water Surface")
    v = part("Along-Channel Velocity")
    side = part("Cross-Channel Velocity")
    assert v.shape == side.shape == (len(d),len(heights))
    good = ((d[:,None]>0) & (heights[None,:]<.85*d[:,None]) & (abs(v)<6) & (abs(side)<6))
    return t[use], np.where(good,-v,np.nan)


def forecast_windows(inventory):
    checked("observed.zip")
    with ZipFile(RAW/"observed.zip") as z:
        for site in PROFILES:
            t, series = read_matrix(z,site)
            for month in ISSUES:
                starts = stamp(month+"-15")
                clockline = starts + np.arange(-2*PERIOD,PERIOD)*STEP
                row = dict(site=site, month=month, rows=0)
                inventory.append(row)
                if month in SKIP:
                    row["status"] = "earlier final test"
                    continue
                if any(stamp(m+"-01") <= clockline[0] < stamp(m+"-01")+28*1440 for m in SKIP):
                    row["status"] = "history overlaps earlier final test"
                    continue
                chosen = (t>=clockline[0]) & (t<=clockline[-1])
                xx = np.full((len(clockline),series.shape[1]), np.nan)
                xx[np.searchsorted(clockline,t[chosen])] = series[chosen]
                prior = xx[:2*PERIOD]
                active = np.isfinite(prior).any(1)
                row["rows"] = int(active.sum())
                if not row["rows"]:
                    row["status"] = "no earlier profiles"
                    continue
                good = np.flatnonzero(np.isfinite(prior[active]).mean(0) >= .90)
                bins = max(np.split(good,np.flatnonzero(np.diff(good)>1)+1),key=len)
                if len(bins)<5:
                    row["status"] = "narrow support"
                    continue
                y = layers(xx[:,bins])
                row.update(first_bin=bins[0]+1, last_bin=bins[-1]+1)
                counts = [int(finite(g).sum()) for g in np.split(y,3)]
                row.update(early=counts[0], late=counts[1], actual=counts[2])
                if min(counts)<.80*PERIOD:
                    row["status"] = "coverage"
                    continue
                row["status"] = "usable"
                row["last"] = bool(np.isfinite(y[2*PERIOD-1]).all())
                yield site, month, clockline[:2*PERIOD], y[:2*PERIOD], clockline[2*PERIOD:], y[2*PERIOD:]


def project(t, y, target):
    assert t[-1]<target.min() and t[-1]+STEP == target.min()
    predictions = {}
    for days in (14,28):
        for key, extra in FREQ.items():
            left = -days*DAY
            values, cond = astronomical(t[left:],y[left:],target,extra,False)
            assert np.isfinite(values).all() and cond < 1000
            predictions[key+str(days)] = values
    if np.isfinite(y[-1]).all():
        predictions["hold"] = np.broadcast_to(y[-1], (len(target),2))
    return predictions


def evaluate(site, month, at, obs, predictions, days, runs, baseline="base14"):
    ok = finite(obs)
    masked = {k:np.where(ok[:,None],x,np.nan) for k,x in predictions.items()}
    # A harmonic forecast has no prescribed depth mean. Its layer mean is
    # predicted as well. Score one candidate with its own mean and the
    # reference independently to avoid imposing an observed-water constraint.
    def turns(val):
        return score(at, obs, {"trial": val}, "trial", val.mean(1))["arms"]["trial"]

    for k, p in masked.items():
        r = turns(p)
        issue = dict(site=site, month=month, method=k)
        row = dict(**issue, rmse=r["rmse_m_s"], samples=int(ok.sum()),
                   hits=r["opposed_hits"], false=r["opposed_false"],
                   misses=r["opposed_misses"])
        # The reader exempts 'last' from the common-discharge constraint.
        # Use that slot for the separately predicted reference column.
        both = score(at, obs, {"trial":p, "last":masked[baseline]},
                     "last", p.mean(1))["arms"]["trial"]["direction"]
        for direction in DIRECTIONS:
            row[direction+"_joint"] = both[direction]["joint"]
            row[direction+"_joint_mae"] = both[direction]["trial_mae_min"]
            row[direction+"_joint_ref"] = both[direction]["base_mae_min"]
            b = r["direction"][direction]
            n = b["measured"]
            row[direction+"_n"] = n
            row[direction+"_lost"] = b["missed"]
            row[direction+"_timed"] = b["joint"]
            row[direction+"_mae"] = b["trial_mae_min"]
            row[direction+"_penalty"] = ((b["trial_mae_min"] or 0.)*b["joint"]+
                                         (n-b["joint"])*90)/n if n else np.nan
        residual = (obs-p)**2
        for name, sl in [("week1",slice(None,7*DAY)),("week2",slice(7*DAY,None)),
                         ("final",slice(-DAY,None))]:
            row[name] = np.sqrt(np.nanmean(residual[sl])) if ok[sl].mean()>=.8 else np.nan
        for j in range(14):
            w = slice(j*DAY,(j+1)*DAY)
            days.append(dict(**issue, day=j+1, valid=int(ok[w].sum()),
                             rmse=np.sqrt(np.nanmean(residual[w])) if ok[w].mean()>=.8 else np.nan))
        runs.append(row)


def summarize(runs, baseline="base14"):
    frame = pd.DataFrame(runs)
    each = frame.pivot(index=["month","site"],columns="method",values="rmse")
    summary = []
    for arm,g in frame.groupby("method"):
        paired = each[[arm,baseline]].dropna() if arm!=baseline else each[[arm]].dropna()
        diff = paired[arm]-paired[baseline]
        blocks = diff.groupby(level="month").agg(["sum","count"]).to_numpy()
        rng = np.random.default_rng(20261229)
        sel = rng.integers(len(blocks),size=(5000,len(blocks)))
        b = blocks[sel].sum(1)
        lower,upper = np.quantile(b[:,0]/b[:,1],[.025,.975])
        row = dict(method=arm, n=len(g), months=len(blocks), error=g.rmse.mean(),
                   median_change=diff.median(), change=diff.mean(), lo=lower, hi=upper,
                   wins=int((diff < -1e-10).sum()), losses5=int((paired[arm]>1.05*paired[baseline]).sum()),
                   week1=g.week1.mean(), week2=g.week2.mean(), day14=g.final.mean(),
                   hits=g.hits.sum(), false=g.false.sum(), missed=g.misses.sum())
        if "hold" in each.columns:
            row.update(against_hold=int((each[arm]<each["hold"]).sum()),
                       valid_hold=int(each["hold"].notna().sum()))
        for way in DIRECTIONS:
            n = g[way+"_n"]
            row[way+"_n"] = n.sum()
            row[way+"_lost"] = g[way+"_lost"].sum()
            row[way+"_penalty"] = (g[way+"_penalty"]*n).sum()/n.sum() if n.sum() else np.nan
        summary.append(row)
    return pd.DataFrame(summary)


def run():
    days, runs, inventory, marks = [], [], [], {}
    for site, month, t, y, at, obs in forecast_windows(inventory):
        p = project(t,y,at)
        marks[site+"-"+month] = {k: hashlib.sha256(v.tobytes()).hexdigest() for k,v in p.items()}
        evaluate(site,month,at,obs,p,days,runs)
    Path("forecast-hashes.json").write_text(json.dumps(marks,indent=2)+"\n")
    for name,tab in [("coverage",pd.DataFrame(inventory)),("daily",pd.DataFrame(days)),
                     ("issues",pd.DataFrame(runs)),("summary",summarize(runs))]:
        tab.to_csv(name+".csv", index=False, float_format="%.10g")
    print(pd.DataFrame(inventory).status.value_counts())


if __name__ == "__main__":
    run()
