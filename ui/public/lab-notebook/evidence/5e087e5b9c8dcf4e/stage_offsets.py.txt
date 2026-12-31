"""Recover unadjusted and fixed-offset water-level errors from published moments."""

from collections import defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timedelta
import hashlib
import io
import json
from math import fsum, hypot, isclose, sqrt
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TRANSITION = ROOT / "freeport_transition_20261231"
CLOCK = ROOT / "cross_channel_risk_20261231" / "events.csv"
HASH = {
    CLOCK: "3f89687bd4367dee09f68010b17a8a1bc1eae57ffc491babf148d60e71e07ad2",
    TRANSITION / "starts.csv": "45fe6d6fd06322d0e3946ead005ca6182b5066ce903e31357ce6944696403fec",
    TRANSITION / "offsets.csv": "97fc226db250cce3f4026468224074191455e209f396f74a7beb8e9b27306084",
    TRANSITION / "pooled.csv": "6be1a95cceee762f6b54fe1ea2d612cc6000fbe5bf1c28236e1f91ce1d1873e1",
    TRANSITION / "within.csv": "eb5d2821f4f36fc83932393e4d033432a5c8bc258d32cf4567231fe9db0daf45",
    HERE / "plan.md": "a75db1c5ec8b6e1325b129db4ef282688e3d271faa3d693e3b1218e070fb22bb",
}
EARLY = ("08-19", "09-03")
LATER = ("10-03", "10-18", "11-02", "11-19")
DELAYED = ("week_half", "week_day", "ten_day")
MODELS = ("base", "dsm", "paired", "coupled", *DELAYED)
PERIODS = ("all", "week1", "week2")
RULES = ("raw", "launch", "within", "prior_base", "prior_own", "mid_base", "mid_own")
SITES = "DLC FPT GES GSS MIR RYF SDC SGG SSS SUT".split()
PLACES = "USBR midpoint USGS CDEC photo_USBR photo_USGS photo_CDEC".split()


def records(path):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(data).hexdigest() == HASH[path], path
    if path.suffix == ".csv":
        return [r for r in csv.DictReader(io.StringIO(data.decode("utf-8")))
                if r.get("field", "stage") == "stage"]


def table(path, columns):
    rows = records(path)
    output = {tuple(row[k] for k in columns.split()): row for row in rows}
    assert len(output) == len(rows)
    return output


def dates():
    windows = {}
    for row in records(CLOCK):
        d = row["day"]
        a, b = (datetime.fromisoformat(row[k]) for k in ("issued", "ends"))
        assert a.strftime("%Y-%m-%d") == "2026-" + d and a.utcoffset() == timedelta(0)
        assert b-a == timedelta(hours=332 if d == "11-19" else 336)
        assert all(end < a for start, end in windows.values())
        windows[d] = a, b
    assert tuple(windows) == (*EARLY, *LATER)
    return windows


@dataclass(frozen=True)
class Moment:
    n: int
    mean: float
    spread: float
    launch: float
    supported: bool

    def rms(self, correction=0.):
        return hypot(self.spread, self.mean-correction)


def near(a, b):
    assert isclose(a, b, abs_tol=1.e-11, rel_tol=1.e-12), (a, b)


def pool(parts, value, squared=False):
    mean = fsum(p.n * (value(p)**2 if squared else value(p)) for p in parts) / sum(
        p.n for p in parts)
    return sqrt(mean) if squared else mean


def load():
    keys = "start station location method period"
    offsets = table(TRANSITION / "offsets.csv", keys)
    starts = table(TRANSITION / "starts.csv", keys)
    moments = {}
    clocks = dates()
    for key, row in starts.items():
        d, s, place, model, period = key
        assert s in SITES and place in (PLACES if s in ("SUT", "SSS") else ["USBR"])
        assert period in PERIODS and model in MODELS and d in clocks
        assert row["supported"] in ("True", "False")
        n, mean, launch = int(row["n"]), float(row["raw_bias"]), float(row["rmse"])
        assert n > 0 and launch >= 0.
        center = float(starts[d,s,place,model,"all"]["raw_bias"])
        spread = launch
        if period != "all":
            local = offsets.pop(key)
            assert n == int(local["n"]) and mean == float(local["local_offset"])
            assert launch == float(local["fixed_rms"]) and center == float(local["global_offset"])
            spread = float(local["within_rms"])
            assert spread >= 0.
        m = Moment(n, mean, spread, launch, row["supported"] == "True")
        near(m.rms(center), launch)
        near(m.rms()**2, launch**2 + center*(2*mean-center))
        moments[key] = m
    assert not offsets
    for (d,s,place,model,period), m in moments.items():
        for variant in MODELS:
            other = moments[d,s,place,variant,period]
            assert (m.n,m.supported) == (other.n,other.supported)
            if variant in DELAYED and model == "base" and period == "week1":
                # Future changes to the supply cannot affect the first week's direct error.
                assert (m.mean,m.spread) == (other.mean,other.spread)
        primary = moments[d,s,"USBR",model,period]
        assert (m.n,m.supported) == (primary.n,primary.supported)
        if period != "all":
            continue
        parts = []
        for week, max_n in (("week1",672), ("week2",656 if d == "11-19" else 672)):
            part = moments.get((d,s,place,model,week))
            if part:
                assert part.n <= max_n and part.supported == m.supported
                parts.append(part)
        assert sum(p.n for p in parts) == m.n
        assert m.supported == (m.n >= 1008 and len(parts) == 2)
        near(m.mean, pool(parts, lambda p: p.mean))
        near(m.launch, pool(parts, lambda p: p.launch, True))
        near(m.rms(), pool(parts, lambda p: p.rms(), True))
    return moments


def prior_offsets(moments):
    """Require the two complete earlier launches. Never substitute an assessment day."""
    trained = {}
    for key in sorted({(s,pos,model) for d,s,pos,model,t in moments if d in EARLY}):
        rows = [moments.get((d,*key,"all")) for d in EARLY]
        if all(m and m.supported for m in rows):
            trained[key] = pool(rows, lambda p: p.mean)
    return trained


def midpoint_offsets(moments):
    # Never use the full-launch support flag here. It is a separate scoring filter.
    return {(d,s,pos,model): m.mean for (d,s,pos,model,t),m in moments.items() if t == "week1"}


def freeze(moments):
    prior = prior_offsets({k:v for k,v in moments.items() if k[0] in EARLY and k[-1]=="all"})
    mid = midpoint_offsets({k:v for k,v in moments.items() if k[-1]=="week1"})
    assert prior == prior_offsets(moments) and mid == midpoint_offsets(moments)
    return prior, mid


def coverage(moments, prior):
    pairs = sorted({(s,pos) for d,s,pos,model,t in moments})
    for s,pos in pairs:
        for model in MODELS:
            row = dict(site=s, position=pos, method=model, offset_m=prior.get((s,pos,model)))
            for d in (*EARLY,*LATER):
                full = moments.get((d,s,pos,model,"all"))
                row.update({d+"_n": full.n if full else 0, d+"_ok": bool(full and full.supported),
                            d+"_mean_m": full.mean if full else None})
            yield row


def metrics(moments, prior, mid):
    columns = "site location period method span omitted"
    pooled = table(TRANSITION / "pooled.csv", columns)
    within = table(TRANSITION / "within.csv", columns)
    assert set(pooled) == set(within)
    for key in sorted(pooled):
        site, place, period, model, span, omit = key
        a, b = pooled[key], within[key]
        dates_to_use = EARLY if span == "prior" else LATER
        days = [d for d in dates_to_use if d != omit and (d,site,place,model,period) in moments
                and moments[d,site,place,model,period].supported]
        parts = [moments[d,site,place,model,period] for d in days]
        n = sum(p.n for p in parts)
        assert days == a["starts"].split() == b["starts"].split()
        assert n == int(a["n"]) == int(b["n"]) and n > 0
        mean = pool(parts, lambda p: p.mean)
        result = dict(site=site, position=place, period=period, method=model, span=span, omitted=omit,
                      n=n, starts=" ".join(days), prior_ok=(site,place,model) in prior, raw_mean_m=mean)
        for rule in RULES:
            result[rule] = None
        result["launch"] = pool(parts, lambda p: p.launch, True)
        result["within"] = pool(parts, lambda p: p.spread, True)
        result["raw"] = pool(parts, lambda p: p.rms(), True)
        near(result["launch"], float(a["rmse"]))
        near(result["within"], float(b["rmse"]))
        for label,who in (("base","base"),("own",model)):
            if span == "later" and result["prior_ok"]:
                offset = prior[site,place,who]
                result["prior_"+label] = pool(parts, lambda p: p.rms(offset), True)
                near(result["prior_"+label]**2, result["raw"]**2 + offset*(offset-2*mean))
            if period == "week2":
                # Only the previous week of this launch supplies this diagnostic correction.
                squares = [p.n * p.rms(mid[d,site,place,who])**2 for d,p in zip(days,parts,strict=True)]
                result["mid_"+label] = sqrt(fsum(squares)/n)
        yield result


def contrasts(scores):
    """Compare across unique sites. Leaving out an already absent start changes nothing."""
    lookup = {(r["site"],r["period"],r["span"],r["omitted"],r["method"]):r
              for r in scores if r["position"] == "USBR"}
    for span, cuts in (("prior",("all",)), ("later",("all",*LATER))):
        for omit in cuts:
            for period in PERIODS:
                cases = defaultdict(dict)
                for s in SITES:
                    for model in MODELS:
                        full = lookup[s,period,span,"all",model]
                        row = (lookup[s,period,span,omit,model] if omit in full["starts"].split()
                               else full)
                        assert omit not in row["starts"].split()
                        cases[s][model] = row
                    for field in ("n","starts","prior_ok"):
                        assert len({x[field] for x in cases[s].values()}) == 1
                for rule in RULES:
                    available = {s:block for s,block in cases.items() if block["base"][rule] is not None}
                    common = {s:block for s,block in available.items() if block["base"]["prior_ok"]}
                    if not available:
                        continue
                    for label,sites in (("broad",available), ("common",common)):
                        for model in MODELS:
                            own = [block[model][rule] for block in sites.values()]
                            result = dict(span=span, omitted=omit, period=period, support=label,
                                          rule=rule, method=model, count=len(sites),
                                          n=sum(block[model]["n"] for block in sites.values()),
                                          median_m=median(own))
                            for ref in ("base","dsm"):
                                differences = [x-block[ref][rule] for x,block in zip(own,sites.values(),
                                                                                    strict=True)]
                                result[ref+"_median_delta_m"] = median(differences)
                                result[ref+"_better"] = sum(x < -1.e-11 for x in differences)
                                result[ref+"_worse"] = sum(x > 1.e-11 for x in differences)
                            yield result


def save(folder, name, rows):
    with (folder/(name+".csv")).open("x", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main(out):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    records(HERE/"plan.md")
    moments = load()
    prior, mid = freeze(moments)
    support = list(coverage(moments, prior))
    scores = list(metrics(moments, prior, mid))
    summary = list(contrasts(scores))
    out.mkdir(exist_ok=False)
    save(out,"coverage",support)
    save(out,"errors",scores)
    save(out,"summary",summary)
    receipt = dict(predeclared=HASH[HERE/"plan.md"], sources={str(k.relative_to(ROOT)):v
                   for k,v in HASH.items() if k.suffix == ".csv"}, moments=len(moments),
                   pooled=len(scores), certified_as_of_offsets=0, observed_receipts_available=False,
                   elevation_datum_verified=False, historical_only=True, promote=False)
    (out/"receipt.json").write_text(json.dumps(receipt,indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
