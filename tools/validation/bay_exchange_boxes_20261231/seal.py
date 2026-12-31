"""Build and seal numerical forecasts independently of gauge verification."""
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path
import sys
import time

import numpy as np

from grid import DAY, HOUR, RADII, Patch, archive, check, clock, cycle, digest, iso, save, stations
from transport import BRANCHES, fields, simulate


HIST_START = clock("2026-12-17T00:00Z")
HIST_END = clock("2026-12-30T20:00Z")
CANDIDATES = ("node_hold", "node_repeat", "box_hold", "box_repeat", *BRANCHES)
NAMES = ("temperature", "salinity")


def raw_times(start, stop):
    return np.arange(start, stop+1, HOUR, dtype=np.int64)


def issued(reach, times, kind, names):
    data = np.array([[step[k][0] for k in names]
                     for step in (reach.read(int(t), kind).fields for t in times)], dtype=float)
    check(np.isfinite(data).all(), "missing native fields")
    return data.transpose(0, 2, 1)


def source(reach, times):
    return issued(reach, times, "quality", [s+"_source" for s in NAMES])


def earlier(base, reach, start, stop):
    check(start % (2*HOUR) == stop % (2*HOUR) == 0, "archive endpoints")
    path, order = archive(base, reach)
    times = raw_times(start, stop)
    flow = np.zeros((len(times), len(order), 3))
    for i in range(0, len(times), 2):
        label = datetime.fromtimestamp(int(times[i]), timezone.utc).strftime("%Y%m%dT%H%MZ")
        with np.load(path/(label+".npz")) as data:
            flow[i] = np.column_stack([data[k][order] for k in ("level", "u", "v")])
    flow[1::2] = .5*(flow[:-2:2]+flow[2::2])
    check(np.isfinite(flow).all(), "invalid archived current")
    return flow


def record(setup, site, patch, time, steps, initial, driver=None):
    check(len(initial["box"]) == 26, "initial length")
    forecast, audit = simulate(initial, steps, driver)
    fields = {key:np.asarray(x).tolist() for key, x in forecast.items()}
    return dict(case=setup, site=site, radius=patch.radius, group=patch.gauge,
                anchor=int(time), steps=steps, forecast=fields, audit=audit)


def extract(patch, flow, tracers=None):
    return fields(patch, flow[:, :, 0], flow[:, :, 1:], tracers)


def archive_run(base, reach, patches, report):
    # A given restart can only see the data slice ending at that restart.
    for anchor in range(clock("2026-12-19T00:00Z"), clock("2026-12-29T00:00Z")+1, DAY):
        times = raw_times(anchor-25*HOUR, anchor)
        flow = earlier(base, reach, anchor-26*HOUR, anchor)[1:]
        thermal = source(reach, times)
        steps = min(12*24, (HIST_END-anchor)//HOUR)
        for name, patch in patches:
            try:
                past = extract(patch, flow, thermal)
                yield record("archive", name, patch, anchor, steps, past)
            except ValueError as failure:
                report["excluded"].append([name, patch.radius, iso(anchor), str(failure)])


def native_run(base, reach, patches, report):
    anchor = clock(report["through"])
    first = clock(report["source_start"])
    cut = first+25*HOUR
    end = max(int(t) for (k, _), day in reach.days.items() if k == "flow" for t in day.layout.times)
    end = min(end, clock(report["cycle"])+14*DAY)
    report["withhold_hour"] = iso(cut)
    report["last_flow"] = iso(end)
    check(first < cut < anchor < end, "native range")
    # Separate the held-out numerical test from the full source continuation.
    for label, start, stop, corrected in (
            ("withhold", cut, anchor, False),
            ("prospective", anchor, end, False),
            ("prospective_corrected", anchor, end, True)):
        steps = (stop-start)//HOUR
        past_times = raw_times(start-25*HOUR, start)
        force_times = raw_times(start-25*HOUR, stop)
        water = issued(reach, force_times, "flow", ("level", "u", "v"))
        tracers = issued(reach, past_times, "quality", NAMES) if corrected else source(reach, past_times)
        for name, patch in patches:
            try:
                past = extract(patch, water[:26], tracers)
                driver = extract(patch, water[25:])
                yield record(label, name, patch, start, steps, past, driver)
            except ValueError as failure:
                report["excluded"].append([label, name, patch.radius, str(failure)])


def support(reach, links):
    for name, spec in links.items():
        for radius in RADII:
            patch = Patch.connected(reach.mesh, spec["node"], radius)
            if patch.report()["usable"]:
                yield name, patch


def payload(rows, path, report):
    check(not path.exists(), "refuse to overwrite a prediction")
    n = {}
    with path.open("xb") as file, gzip.GzipFile(fileobj=file, mode="wb", mtime=0) as zipped:
        for row in rows:
            zipped.write((json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False)
                          +"\n").encode())
            n[row["case"]] = n.get(row["case"], 0)+1
    report.update(sealed=iso(int(time.time())), n=n, sha256=digest(path))
    return report


def main(base, dest, variant):
    reach, meta, bay = cycle(base)
    links = stations(base, clock(meta["cycle"]))
    version = base/"native-cycle/versions/ours"
    patches = list(support(reach, links))
    report = dict(cycle=meta["cycle"], created=meta["created"], through=bay["source_native_through"],
                  source_start=bay["now"], methods=CANDIDATES, fields=NAMES,
                  grid_sha256=digest(version/"geometry/bay.json"),
                  index_sha256=digest(version/"index.json"), stations=links,
                  input=bay["flow_source"], excluded=[])
    check(variant in ("history", "issued"), "unknown trial")
    build = archive_run if variant == "history" else native_run
    payload(build(base, reach, patches, report), dest/(variant+".jsonl.gz"), report)
    if variant == "issued":
        check(clock(report["sealed"]) < clock(report["through"])+HOUR, "too late")
    save(dest/(variant+".json"), report)
    print(report["n"], report["excluded"][:3], report["sha256"])


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
