"""Test dry-reach thresholds and transfer of measurable wave changes."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import numpy as np

from issued import FIRST, HOUR, sha
from prospective import CACHE, HOURS, PRIOR, forecast, route


def confidence(up, down):
    """Fraction of recent outlet-change error removed by a transported upstream change."""
    dx = up[6:]-up[:-6]
    dy = down[6:]-down[:-6]
    residual = dy-dx
    power = float(dy@dy)
    bound = float(dx@dx)
    skill = max(0., 1-float(residual@residual)/power) if power > 0 else 0.
    gain = min(1., max(0., float(dx@dy)/bound)) if bound > 0 else 0.
    return skill, gain


def alternatives(row, spec, initial, ratio):
    downstream = row["points"][spec["downstream"]]
    upstream = row["points"][spec["upstream"]]
    clocks = np.array(upstream["hours"])
    pub = row["pub"]
    issue = row["issue"]
    if max(upstream["acquired"], downstream["acquired"], upstream["last"], downstream["last"]) > issue:
        raise ValueError("Post-issue sample")
    grid = np.flatnonzero((HOURS > 0) & (issue+HOUR*HOURS > pub))
    targets = clocks[issue+HOUR*clocks > pub].astype(int)-FIRST
    y = np.array(downstream["history"])
    covered = np.flatnonzero(issue+HOUR*HOURS[PRIOR] <= downstream["last"])[-48:]
    if len(covered) != 48:
        raise ValueError("Insufficient earlier reported flow")
    recent = covered[-24:]
    dry = bool(np.all(y[recent] == 0.))
    y0 = float(y[-1])
    q = np.array(upstream["history"])
    published = np.interp(HOURS[~PRIOR], clocks, upstream["issued"])
    track = np.r_[q, np.maximum(0., q[-1]+published-upstream["issued"][0])]
    base = np.array(initial["forecast"]["issued"])
    diagnostics = {}
    additional = {}
    for name in ("one", "two"):
        host = np.array(initial["forecast"][name+"_handover"])
        changed = np.array(initial["forecast"][name+"_change"])
        routed, _ = route(track, ratio, name)
        fraction = route((HOURS>0).astype(float), ratio, name)[0][targets]
        skill, slope = confidence(routed[covered], y[covered])
        diagnostics[name] = dict(dry=dry, skill=skill, gain=slope)
        ceiling = float(np.max(routed[recent]))
        excess = np.maximum(0., routed[targets]-ceiling)
        wet = np.flatnonzero(routed[grid] > ceiling)
        first = int(grid[wet[0]]) if wet.size else len(HOURS)
        gate = np.where(targets >= first, host, 0.)
        bounded = np.maximum(excess, base-downstream["issued"][0])
        # No measured future value enters the gate. A crossing between sparse
        # published targets can reopen the channel at the next target.
        additional[name+"_dry_bound"] = bounded if dry else host
        additional[name+"_dry_gate"] = gate if dry else host
        additional[name+"_permission"] = gate if dry else skill*host+(1-skill)*base
        additional[name+"_permission_change"] = gate if dry else skill*changed+(1-skill)*base
        for key, w in (("quiet", skill), ("gain", slope)):
            motion = routed[targets]-routed[covered[-1]]
            result = (1-fraction)*np.maximum(0., y0+w*motion)+fraction*base
            additional[name+"_"+key+"_raw"] = result
            additional[name+"_"+key] = gate if dry else result
    if not all(np.isfinite(q).all() and min(q) >= 0 for q in additional.values()):
        raise ArithmeticError("Invalid discharge")
    return {k:v.tolist() for k,v in additional.items()}, diagnostics


def generate(inputs, earlier, receipt, dest):
    prior = json.loads(receipt.read_bytes())
    inventory = Path(__file__).resolve().parents[1]/"cache_issues_20261231/inventory.json"
    meta = json.loads(inventory.read_bytes())
    if not (sha(inputs) == meta["clocksSHA256"] == prior["inputSHA256"]
            and sha(earlier) == prior["estimateSHA256"]):
        raise ValueError("Original inputs changed")
    dest.mkdir(mode=0o700)
    file = dest/"estimates.jsonl"
    counts = Counter()
    details = defaultdict(list)
    cache_length = meta["map"][CACHE]["metres"]
    with inputs.open() as runs, earlier.open() as old, file.open("x") as out:
        for line in runs:
            row = json.loads(line)
            for key in row["pairs"]:
                link = meta["map"][key]
                previous = json.loads(next(old))
                if forecast(row, link, cache_length) != previous:
                    raise ValueError("Previously frozen forecast did not reproduce")
                extra, audit = alternatives(row, link, previous, link["metres"]/cache_length)
                details[key].append(audit)
                counts[key] += 1
                previous["forecast"].update(extra)
                previous["weights"] = audit
                out.write(json.dumps(previous, separators=(",", ":"), allow_nan=False)+"\n")
        if next(old, "") or counts != prior["counts"]:
            raise ValueError("Launch mismatch")
    file.chmod(0o400)
    audit = {k:{name:dict(dry=sum(v[name]["dry"] for v in launch),
                          positiveSkill=sum(v[name]["skill"]>0 for v in launch),
                          medianSkill=float(np.median([v[name]["skill"] for v in launch])),
                          medianGain=float(np.median([v[name]["gain"] for v in launch])))
                for name in ("one","two")} for k,launch in details.items()}
    item = dict(counts=counts, original=prior["estimateSHA256"], inputSHA256=sha(inputs),
                estimateSHA256=sha(file), weights=audit)
    with (dest/"freeze.json").open("x") as out:
        json.dump(item, out, indent=2, allow_nan=False)
        out.write("\n")


if __name__ == "__main__":
    generate(*(Path(p) for p in sys.argv[1:]))
