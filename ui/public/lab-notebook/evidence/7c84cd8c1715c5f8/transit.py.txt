"""Use only each donor's earlier motion and measurements. Do not read a target score."""
import csv
from math import exp, isfinite
import sys

from supply import DATES, GRAPH, HELD, HERE, STAMP, TRACE, VAL, digest, fetch, save


def gather(case, archive):
    source = GRAPH / (case + "-meter-innovation.csv")
    weights = GRAPH / (case + "-weights.json")
    window = GRAPH / (case + "-prelocation.json")
    for path in (source, weights, window):
        archive["hashes"][str(path.relative_to(VAL))] = digest(path)
    clock = fetch(window)
    assert clock["issue"] == STAMP[case] and clock["hours"] == 25
    checks = fetch(weights)
    labels = fetch(TRACE)["opening"]["distances"]
    state = {}
    with source.open() as f:
        items = list(csv.DictReader(f))
    merged = zip(items, checks["gauge_cells"], checks["span_m"], checks["gross_m"], strict=True)
    for entry, cell, span, gross in merged:
        # Match by model ID and station distance; two stations use aliases.
        assert entry["case"] == case and int(entry["cell"]) == cell
        channel = int(entry["channel"])
        names = [k for k,r in labels.items() if int(r["channel"]) == channel
                 and abs(r["m"]-float(entry["m"])) < .01]
        assert len(names)==1
        station = archive["station"][names[0]]
        assert channel == archive["channels"][station]
        assert station not in state and station not in HELD
        assert 0 <= span <= gross + 1e-7 and isfinite(gross)
        eligible = int(entry["hours"]) >= 20 and float(entry["max_gap_min"]) <= 180
        assert (entry["eligible"]=="True") == eligible
        # Original score is meter minus model, the opposite of the transfer convention.
        bias = -float(entry["point_bias"]) if eligible else None
        state[station] = dict(span=span, gross=gross, point=bias)
    assert len(state)==35
    return state


def transfer(name, earlier, sources):
    if earlier==0:
        return 0., "no agreement"
    if name=="confirmation":
        points = [s["point"] for s in sources]
        if None in points:
            return 0., "prelaunch gap"
        if any(x*earlier <= 0 for x in points):
            return 0., "prelaunch disagreement"
        return min([earlier]+points, key=abs), "confirmed"
    length = {"travel":"gross","excursion":"span"}[name]
    weights = []
    for d in sources:
        scale = d[length]
        ratio = d["path_m"]/scale if scale else 4.
        weights.append(exp(-.5*ratio**2) if ratio<=3. else 0.)
    return earlier*min(weights), "moving" if min(weights) else "beyond reach"


def main(method):
    path = HERE / "neighbors-frozen.json"
    original = fetch(path)
    assert original["method"] == "neighbors"
    assert all(digest(VAL / p)==v for p,v in original["hashes"].items())
    original.update(method=method, basis=digest(path))
    for c in DATES:
        case = "nov19" if c == "december" else c
        before = gather(case, original)
        turn = original["windows"][c]
        assert STAMP[case] <= turn["cutoff"]
        turn["prelaunch"] = case
        for site, rule in turn["adjustments"].items():
            inputs = [g | before[g["site"]] for g in original["pairs"][site]]
            assert len(inputs)==2 and all(x["site"]!=site for x in inputs)
            prior = rule["shift"]
            shift, why = transfer(method, prior, inputs)
            assert abs(shift)<=abs(prior) and shift*prior >= 0
            rule.update(shift=shift, prior_shift=prior, why=why, inputs=inputs)
    save(method+"-frozen", original)


if __name__ == "__main__":
    main(sys.argv[1])
