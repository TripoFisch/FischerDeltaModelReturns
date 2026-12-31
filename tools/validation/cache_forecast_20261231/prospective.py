"""Water already in transit and the published forecasts. No verification access."""
from collections import defaultdict
import json
import math
from pathlib import Path
import sys

import numpy as np

from issued import FIRST, HOUR, sha

CACHE = "11451800-11452500"
HOURS = np.arange(FIRST, 337)
STEPS = {"shift": 0, "one": 1, "two": 2}
PRIOR = HOURS <= 0


def route(q, ratio, name):
    """Integrate the known boundary over hourly intervals, including a long warm-up."""
    stages = STEPS[name]
    if ratio <= 0 or len(q) != len(HOURS) or not np.isfinite(q).all() or min(q) < 0:
        raise ValueError("Invalid length or boundary")
    lag = (9 if stages else 13)*ratio
    boundary = np.interp(HOURS-lag, HOURS, q)
    if not stages:
        return boundary, 0.
    a = math.exp(-stages/(4*ratio))
    storage = [float(boundary[0])]*stages
    result = []
    for v in boundary.tolist():
        for k in range(stages):
            storage[k] = a*storage[k]+(1-a)*v
            v = storage[k]
        result.append(v)
    change = math.fsum(s-boundary[0] for s in storage)*a/(1-a)
    error = HOUR*(math.fsum(boundary-result)-change)
    if abs(error) >= 1e-5:
        raise ArithmeticError("Reservoir closure")
    return np.array(result), error


def forecast(launch, spec, cache_length):
    origin = launch["issue"]
    upstream = launch["points"][spec["upstream"]]
    downstream = launch["points"][spec["downstream"]]
    for site in (upstream, downstream):
        if site["last"] > origin or site["acquired"] > origin:
            raise ValueError("Leak past the nominal issue")
    ratio = spec["metres"]/cache_length
    clocks = np.asarray(upstream["hours"])
    if list(clocks) != downstream["hours"] or not np.all(clocks == np.floor(clocks)):
        raise ValueError("Trajectory clocks")
    times = origin+clocks.astype(int)*HOUR
    future = times > launch["pub"]
    targets = np.nonzero(future)[0]
    indexes = clocks[future].astype(int)-FIRST
    base = np.array(downstream["issued"])[targets]
    held = float(downstream["history"][-1])
    forecasts = {"issued": base, "hold": np.full_like(base, held),
                 "publishedHold": np.full_like(base, float(downstream["publishedHold"]))}
    signal = np.asarray(upstream["history"])
    available = origin+HOURS[PRIOR]*HOUR <= downstream["last"]
    last = np.flatnonzero(available)[-24:]
    if len(last) < 24 or len(signal) != PRIOR.sum():
        raise ValueError("History missing")
    published = np.interp(HOURS[~PRIOR], clocks, upstream["issued"])
    changes = np.maximum(0., signal[-1]+published-upstream["issued"][0])
    scenarios = {"still": np.full_like(published, signal[-1]), "public": published, "change": changes}
    gauge = np.array(downstream["history"])[last]
    diagnostics = {}
    for name in STEPS:
        fraction, _ = route((HOURS > 0).astype(float), ratio, name)
        w = fraction[indexes]
        if not np.all((w >= 0) & (w <= 1)):
            raise ArithmeticError("Invalid mixing fraction")
        info = dict(maxResidual=0., clipCount={})
        for method, post in scenarios.items():
            raw, residual = route(np.r_[signal, post], ratio, name)
            bias = float(np.median(gauge-raw[last]))
            if "source" in info and bias != info["source"]:
                raise ArithmeticError("Post-issue dependency in prior water")
            info["source"] = bias
            info["clipCount"][method] = int(np.sum(raw[indexes]+bias < 0))
            info["maxResidual"] = max(info["maxResidual"], abs(residual))
            forecasts[name+"_"+method] = np.maximum(0., raw[indexes]+bias)
        forecasts[name+"_handover"] = (1-w)*forecasts[name+"_still"]+w*base
        diagnostics[name] = info
    return dict(pair=spec["upstream"]+"-"+spec["downstream"], issue=origin, pub=launch["pub"],
                source=downstream["source"], site=spec["downstream"], targets=times[future].tolist(),
                forecast={k: v.tolist() for k,v in forecasts.items()}, water=diagnostics)


def freeze(inputs, dest, inventory):
    manifest = json.loads(inventory.read_bytes())
    if sha(inputs) != manifest["clocksSHA256"]:
        raise ValueError("Frozen inputs changed")
    dest.mkdir(mode=0o700)
    file = dest/"estimates.jsonl"
    audit = defaultdict(list)
    with inputs.open() as f, file.open("x") as out:
        for line in f:
            launch = json.loads(line)
            for k in launch["pairs"]:
                data = forecast(launch, manifest["map"][k], manifest["map"][CACHE]["metres"])
                audit[k].append(data["water"])
                out.write(json.dumps(data, separators=(",", ":"), allow_nan=False)+"\n")
    file.chmod(0o400)
    cases = {}
    for k, rows in audit.items():
        if len(rows) != manifest["pairs"][k]["rows"]:
            raise ValueError("Count mismatch")
        cases[k] = {name:dict(maxResidual=max(r[name]["maxResidual"] for r in rows),
                              clips={s:sum(r[name]["clipCount"][s] for r in rows)
                                     for s in ("still","public","change")},
                              medianSource=float(np.median([r[name]["source"] for r in rows])))
                    for name in STEPS}
    receipt = dict(estimateSHA256=sha(file), inputSHA256=sha(inputs), scriptSHA256=sha(Path(__file__)),
                   counts={k:len(v) for k,v in audit.items()}, water=cases)
    with (dest/"forecast.json").open("x") as out:
        json.dump(receipt, out, indent=2, allow_nan=False)
        out.write("\n")


if __name__ == "__main__":
    freeze(Path(sys.argv[1]), Path(sys.argv[2]),
           Path(__file__).resolve().parents[1]/"cache_issues_20261231/inventory.json")
