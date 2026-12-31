"""Reconstruct three station forecasts strictly from previously released measurements."""
from collections import Counter
from contextlib import closing
import gzip
import json
from pathlib import Path
import sys
import time

import numpy as np

from coupled import DELTA, Joined, unpack
from fdmr_plugins.salinity import from_conductance
from fdmr_runner.baselines import persistence
from grid import DAY, HOUR, check, clock, cycle, db, digest, iso, save
from network import TIDE_FREQUENCIES, catalogue
from origins import record

FIRST = clock("2026-12-04T18:00Z")
STOP = clock("2026-12-08T00:00Z")
BREAK = clock("2026-12-06T12:00Z")
COAST = "exploratorium-seabird"
CASES = {
    "ANH": ("live:ours", "delta", "ec", "specific_conductance", "cdec"),
    "SCQC1": ("live", "bay", "salinity", "salinity", "ndbc"),
    COAST: ("live", "bay", "salinity", "salinity", "erddap:erddap.cencoos.org"),
}
STEPS = 24.8412*HOUR*np.arange(1, 15)
METHODS = ("issued", "regular", "overtides", "analog", "equal", "supply", "holding")
COLUMNS = """
    SELECT b.cycle,b.point,c.recorded,r.published,b.state,p.element
    FROM baseline_snapshots b JOIN cycles c USING(cycle,kind)
    JOIN points p ON p.id=b.point JOIN publication_receipts r USING(cycle,kind)
    WHERE b.kind=? AND p.reach=? AND p.field=? AND p.parameter=? AND p.source=?
    AND p.site=? AND p.relation IS NULL
"""


def observations(row, anchor, is_ec):
    issued, _, captured, published, text, element = row
    state = json.loads(text)
    check(issued == state["origin"] and captured == state["captured_at"]
          and issued <= captured <= published < anchor, "unpublished history")
    t, y = unpack(state, published, anchor, "uS/cm" if is_ec else "psu")
    check(np.all((anchor-14*DAY <= t) & (t <= issued)), "history interval")
    return t, y, dict(issued=issued, captured=captured, published=published, element=element,
                      count=len(t), latest=int(t[-1]) if len(t) else None)


def previous(conn, name, issue, element=None):
    key = CASES.get(name, CASES["ANH"])
    row = conn.execute(COLUMNS+" AND r.published<? ORDER BY r.published DESC,b.cycle DESC,p.id DESC LIMIT 1",
                       (*key, name, issue)).fetchone()
    if row is None:
        return None, {"status":"no previous receipt"}
    if element is not None and row[-1] != element:
        return None, {"status":"different element"}
    ec = key[2] == "ec"
    t, raw, status = observations(row, issue, ec)
    data = from_conductance(raw) if ec else raw
    if len(t) < 96 or t[-1]-t[0] < 7*DAY:
        return None, dict(status="sparse", **status)
    if issue-t[-1] > 25*HOUR:
        return None, dict(status="too old", **status)
    cohort = "recent" if issue-t[-1] <= 6*HOUR else "stale"
    check(np.isfinite(data).all(), "bad station history")
    return (t, data), dict(status=cohort, **status)


def supply_mesh(base, conn):
    """Use the original static junction cuts, admitting only already published gauge locations."""
    reach, meta, _ = cycle(base)
    nodes, sensors = catalogue(base, reach)
    target, = (s["index"] for s in sensors if s["id"] == "ANH")
    excluded = {s["id"] for s in sensors} | {"MSL"}
    records = list(conn.execute("SELECT DISTINCT p.site,p.element "+DELTA+" ORDER BY 1,2", (FIRST,)))
    names = Counter(name for name, _ in records)
    places = Counter(i for _, i in records)
    eligible = {i:s for s, i in records if names[s] == places[i] == 1 and s not in excluded}
    model = Joined(base/"native-cycle/versions/ours", reach, nodes, meta, eligible, .5)
    check(len(model.report["cuts"]) == 22, "geometry changed")
    return model, target, len(nodes)


def background(data, end):
    t, y = data
    include = ((end[:, None]-25*HOUR < t[None, :]) & (t[None, :] <= end[:, None]))
    avg = np.full(len(end), np.nan)
    for j, mask in enumerate(include):
        if mask.sum() >= 12 and np.ptp(t[mask]) >= 16*HOUR:
            avg[j] = y[mask].mean()
    return avg


def supply(conn, issue, geometry, last, support):
    model, target, first = geometry
    earlier = np.r_[last, last-STEPS]
    profiles = np.full((first+len(model.entry), len(earlier)), np.nan)
    for index, link in enumerate(model.entry, first):
        if not link["connected"]:
            continue
        check(link["site"] not in CASES, "nearby target included in supply")
        data, status = previous(conn, link["site"], issue, link["element"])
        support[link["site"]] = status
        if data is not None:
            profiles[index] = background(data, earlier)
    out = np.full(len(STEPS), np.nan)
    for k in range(len(STEPS)):
        use = np.isfinite(profiles[:, 0]) & np.isfinite(profiles[:, k+1])
        weights = model.transfer(target, use)
        if weights is None:
            continue
        ids, graph = weights
        check(target not in ids and np.min(ids) >= first, "self or marine constraint")
        out[k] = abs(graph[target]@(profiles[ids, 0]-profiles[ids, k+1]))
    return out


def harmonic(t, y, issue, future, overtide):
    frequencies = TIDE_FREQUENCIES
    if overtide:
        m2, s2 = frequencies[:2]
        frequencies = np.r_[frequencies, 2*m2, m2+s2, 3*m2]

    def design(time_axis):
        z = (time_axis[:, None]-issue)*frequencies
        return np.column_stack((np.ones(len(z)), np.cos(z), np.sin(z)))
    basis = design(t)
    coeff, _, rank, _ = np.linalg.lstsq(basis, y, rcond=None)
    check(rank == basis.shape[1], "unsupported harmonic")
    recent = t >= issue-25*HOUR
    delta = 0.
    if recent.sum() >= 12 and np.ptp(t[recent]) >= 16*HOUR:
        delta = np.mean((y-basis@coeff)[recent])
    return design(future)@coeff+delta


def bracket(t, y, desired, limit):
    right = np.clip(np.searchsorted(t, desired), 1, len(t)-1)
    left = right-1
    inside = (t[left] <= desired) & (desired <= t[right])
    observed = (desired == t[left]) | (desired == t[right])
    fresh = observed | (t[right]-t[left] <= limit)
    return np.where(fresh & inside, np.interp(desired, t, y), np.nan)


def center(changes, errors):
    sigma = np.median(errors)
    if sigma == 0:
        return np.median(changes)
    order = np.argsort(changes)
    weight = 1/(1+(errors[order]/sigma)**2)
    threshold = .5*weight.sum()
    curve = weight.cumsum()
    lo = int(np.searchsorted(curve, threshold, side="left"))
    hi = int(np.searchsorted(curve, threshold, side="right"))
    return .5*(changes[order[lo]]+changes[order[hi]])


def analog(t, y, target, distance):
    initial = bracket(t, y, t[-1]-STEPS, 75*60)
    after = bracket(t, y, target[:, None]-STEPS, 75*60)
    results = np.full((len(target), 3), np.nan)
    for i, changes in enumerate(after-initial):
        ok = np.isfinite(changes)
        if ok.sum() >= 3:
            results[i, 0] = y[-1]+np.median(changes[ok])
        common = ok & np.isfinite(distance)
        if common.sum() >= 3:
            results[i, 1] = y[-1]+np.median(changes[common])
            results[i, 2] = y[-1]+center(changes[common], distance[common])
    return results


def compute(conn, name, current, geom, info):
    cycle_id, point, captured, published, text, element = current
    ec = name == "ANH"
    # Preserve the published persistence, including its missing status. Its numerical
    # history is used only to verify persistence, never to initialize a candidate.
    series_t, series_y, detail = observations(current, published+1, ec)
    held = json.loads(text)["persistence"]
    info.update(issue=detail, holding="missing" if held is None else "valid")
    if held is not None:
        valid = persistence(series_t, series_y, cycle_id)
        if valid != held:
            info["holding"] = "unverified"
            held = None
    past, detail = previous(conn, name, cycle_id, element)
    info["past"] = detail
    if past is None:
        return
    t, y = past
    check(t[-1] < cycle_id <= captured <= published, "target timing")
    distance = np.full(len(STEPS), np.nan)
    if ec:
        info["delta"] = {}
        distance = supply(conn, cycle_id, geom, t[-1], info["delta"])
        info["comparisons"] = int(np.isfinite(distance).sum())
    issued = conn.execute(
        "SELECT t,value FROM predictions WHERE kind=? AND cycle=? AND point=? AND t>? AND t<=? "
        "AND value IS NOT NULL ORDER BY t",
        (CASES[name][0], cycle_id, point, published, cycle_id+24*HOUR)).fetchall()
    if len(issued) < 2:
        info["skipped"] = "no adjacent future predictions"
        return
    stamp, predicted = map(np.array, zip(*issued))
    check(stamp.min() > published and np.all(np.diff(stamp) > 0), "prediction chronology")
    minute = 17 if name == COAST else 15
    clocks = (15, 0) if ec else (minute,)
    for offset in clocks:
        times = cycle_id//HOUR*HOUR+np.arange(26)*HOUR+offset*60
        times = times[(times > published) & (times <= cycle_id+24*HOUR)]
        pred = bracket(stamp, predicted, times, HOUR)
        hold = np.full(len(pred), np.nan if held is None else float(held))
        if ec:
            pred, hold = from_conductance(pred), from_conductance(hold)
        columns = [harmonic(t, y, cycle_id, times, extended) for extended in (False, True)]
        options = np.column_stack((*columns, analog(t, y, times, distance)))
        values = np.clip(options, y.min(), y.max())
        output = np.column_stack((pred, values, hold))
        yield dict(site=name, minute=offset, issue=cycle_id, release=published, t=times.tolist(),
                   group=detail["status"], clipped=(np.isfinite(options) & (values != options)).sum(0).tolist(),
                   values=[[float(v) if np.isfinite(v) else None for v in row] for row in output])


def forecasts(base, receipt):
    receipt.update(methods=METHODS, cases={})
    with closing(db(base.parent/"scoring219/ledger/sf-bay-delta.sqlite")) as conn:
        geometry = supply_mesh(base, conn)
        receipt["network"] = geometry[0].report
        for site, key in CASES.items():
            status = receipt["cases"][site] = {}
            for issue in conn.execute(COLUMNS+" AND b.cycle>=? AND b.cycle<? ORDER BY b.cycle",
                                      (*key, site, FIRST, STOP)):
                label = iso(issue[0])
                check(label not in status, "multiple issued series at the same site")
                row = status[label] = {}
                yield from compute(conn, site, issue, geometry, row)


def seal(base, dest):
    receipt = {}
    path = dest/"analog.jsonl.gz"
    with path.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as stream:
        for row in forecasts(base, receipt):
            record(stream, row)
    receipt.update(sealed=iso(time.time()), digest=digest(path))
    save(dest/"issued.json", receipt)
    print(receipt["digest"], {k:len(v) for k, v in receipt["cases"].items()})


if __name__ == "__main__":
    seal(*map(Path, sys.argv[1:3]))
