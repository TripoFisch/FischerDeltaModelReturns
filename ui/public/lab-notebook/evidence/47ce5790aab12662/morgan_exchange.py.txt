"""One fixed local heat capacity, with and without previously issued weather."""
from datetime import datetime, timezone
from math import expm1
from statistics import fmean

from morgan_water import DAY, DELAYS, H, HERE, read, save
from morgan_memory import BANDS, LEADS, QUARTERS, calculate, rounded, score

CAPACITY = 4186000.
EXCHANGE = 20.
METHODS = ("held", "season", "fixed", "unforced", "weather")
CHANNELS = HERE.parents[2] / "regions/mississippi-atchafalaya/tidal.json"


def section(z, widths):
    """Trapezoid area up to reference elevation zero."""
    assert len(z) == len(widths) and min(widths) > 0 and z[0] < 0 <= z[-1]
    assert z == sorted(set(z))
    area = 0.
    for a, b, left, right in zip(z, z[1:], widths, widths[1:]):
        height = min(0, b) - a
        width = left + (right-left)*height/(b-a)
        area += height*(left+width)/2
        if b >= 0:
            return dict(area=area, width=width, depth=area/width)
    raise ValueError("no waterline")


def channel():
    reach, = [c for c in read(CHANNELS)["channels"] if c["id"] == "mc-to-bay"]
    assert reach["from"] == "morgan-city"
    first = reach["sections"][0]
    assert first["at_m"] == 0
    return section(first["z"], first["w"])


def valid(run):
    start = run["start"]
    issue = start-12*H
    assert run["complete"] and run["issue"] == issue and issue <= run["ready"] <= start
    assert [item["lead"] for item in run["receipts"]] == list(range(6, 349, 6))
    assert max(row[k]["modified"] for row in run["receipts"] for k in ("index", "field")) == run["ready"]
    assert [t for t, _ in run["series"]] == list(range(start-6*H, start+14*DAY+1, 6*H))
    return dict(run["series"])


def departure(t, air, normal):
    a = t//(6*H)*(6*H)
    f = (t-a)/(6*H)
    time = datetime.fromtimestamp(t-6*H, timezone.utc)
    return (1-f)*air[a] + f*air[a+6*H] - normal[time.strftime("%m-%d")]


def relax(initial, driver, interval_over_tau):
    """Exact mean and endpoint of a linear relaxation with constant driver."""
    response = -expm1(-interval_over_tau)
    mean = driver + (initial-driver)*response/interval_over_tau
    end = initial + (driver-initial)*response
    return mean, end


def integrate(issue, initial, air, normal, depth):
    x = H*EXCHANGE/(depth*CAPACITY)
    weather = unforced = initial
    deviations = []
    for lead in LEADS:
        forced, still = [], []
        base = issue + (lead-1)*DAY
        for hour in range(24):
            t = base+hour*H+H//2
            value, weather = relax(weather, departure(t, air, normal), x)
            control, unforced = relax(unforced, 0., x)
            forced.append(value)
            still.append(control)
        deviations.append(dict(weather=fmean(forced), unforced=fmean(still)))
    return deviations


def assess(metrics):
    failures, wins = [], {}
    for label, block in metrics["bands"].items():
        for c in METHODS[:-1]:
            if not block[c]["rmse"] or block["weather"]["rmse"] > .95*block[c]["rmse"]:
                failures.append(f"{label} RMSE vs {c}")
        for c in ("held", "fixed"):
            if block["weather"]["wrong"] > block[c]["wrong"]:
                failures.append(f"{label} category errors vs {c}")
            if label == "8-14" and block["weather"]["width"] >= block[c]["width"]:
                failures.append(f"week two spread vs {c}")
        wins[label] = []
        for q in QUARTERS:
            g = metrics["quarters"][str(q)][label]
            if g["weather"]["rmse"] < g["unforced"]["rmse"]:
                wins[label].append(q)
            for c in ("held", "fixed"):
                if g["weather"]["rmse"] > 1.05*g[c]["rmse"]:
                    failures.append(f"quarter {q} {label} vs {c}")
        if len(wins[label]) < 2:
            failures.append(f"{label} inconsistent effect")
    for day, g in metrics["lead"].items():
        for c in ("held", "fixed"):
            if g["weather"]["rmse"] > 1.05*g[c]["rmse"]:
                failures.append(f"day {day} vs {c}")
    return dict(wins_by_quarter=wins, passed=not failures, failures=failures)


def evaluate():
    archive = read(HERE / "air.json")
    assert archive["qualified"] and archive["quarterly"] == [8, 9, 8]
    normal = archive["reference"]["selected"]
    assert normal["site"] == "USC00163313" and len(normal["celsius"]) == 366
    forecasts = {r["start"]: valid(r) for r in archive["runs"]}
    base = calculate()
    assert base == read(HERE / "memory.json")
    river = channel()
    result = dict(section=river, days=river["depth"]*CAPACITY/EXCHANGE/DAY, delays={})
    for delay in DELAYS:
        source = base["delays"][str(delay)]
        controls = {s["issue"]: s for s in source["clocks"]}
        assert controls.keys() == forecasts.keys() and len(controls) == 25
        computed = {}
        for issue, clock in controls.items():
            assert clock["latest_change"] <= issue and clock["last"] <= issue - H*delay
            computed[issue] = integrate(issue, clock["anomaly"], forecasts[issue], normal["celsius"], river["depth"])
        for row in source["rows"]:
            p = row["predictions"]
            estimates = computed[row["issue"]][row["lead"]-1]
            p.update({m: p["season"] + correction for m, correction in estimates.items()})
        metrics = score(source["rows"], METHODS)
        result["delays"][str(delay)] = dict(scores=metrics, decision=assess(metrics), rows=source["rows"])
    return rounded(result)


if __name__ == "__main__":
    out = evaluate()
    save(HERE / "exchange.json", out)
    print(out["section"], out["days"])
    for delay, trial in out["delays"].items():
        for key, block in trial["scores"]["bands"].items():
            print(delay, key, [[round(block[m][name], 3) for m in METHODS] for name in ("rmse", "width", "wrong")])
        print(trial["decision"]["wins_by_quarter"], len(trial["decision"]["failures"]))
