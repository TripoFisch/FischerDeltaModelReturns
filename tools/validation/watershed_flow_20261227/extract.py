"""Extract only the public historical series needed by these two offline tests."""

import csv
import datetime as dt
import gzip
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
S = HERE.parent / "scorecard_20261225" / "thirtyfirst"


def save(path, data, fields):
    with (HERE / path).open("w", newline="", encoding="utf8") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(data)


def extract(root):
    sources = {}

    def raw(file):
        data = (root / file).read_bytes()
        sources[file] = hashlib.sha256(data).hexdigest()
        return data

    def opened(file):
        return zipfile.ZipFile(io.BytesIO(raw(file)))

    x = opened("amber24/extract.zip")
    elements = json.loads(x.read("ours-elements.json"))
    assert [e["id"] for e in elements[463:465]] == [489, 490]
    save(
        "junctions.csv",
        [
            (e["id"], e["up"], e["down"])
            for e in elements
            if e["id"]
            in (
                379,
                380,
                381,
                382,
                383,
                384,
                385,
                386,
                387,
                419,
                420,
                421,
                422,
                423,
                424,
                426,
                427,
                428,
                429,
                488,
                489,
                490,
            )
        ],
        "channel up down",
    )
    q = json.loads(x.read("obs.json"))["SUT/flow"]
    hours = csv.DictReader(
        io.StringIO(gzip.decompress((S / "matched.csv.gz").read_bytes()).decode())
    )
    issues = {int(r["issue"]) for r in hours if r["station"] == "381142122015801"}
    ec = json.loads(x.read("obs.json"))["381142122015801/ec"]
    save(
        "prior-ec.csv",
        [
            (t, v, a)
            for t, v, a in ec
            if any(i - 49 * 3600 < t <= i and a <= i for i in issues)
        ],
        "time ec available",
    )
    pairs = []
    for day in (5, 15):
        t = int(dt.datetime(2026, 12, day, tzinfo=dt.UTC).timestamp()) - 900
        pairs.extend((t, a, v, r) for a, v, r in q if t - 90000 < a <= t and r <= t)
    save("prior.csv", pairs, "issue time discharge available")
    reads = []
    for site in ("SUT", "SSS"):
        for r in json.loads(raw(f"amber30/{site}-2026-12-04-E-archive.json")):
            ts = (
                dt.datetime.strptime(r["obsDate"], "%Y-%m-%d %H:%M")
                .replace(tzinfo=dt.timezone(dt.timedelta(hours=-8)))
                .astimezone(dt.UTC)
            )
            if (
                not (5 <= ts.day <= 10 or 15 <= ts.day <= 25)
                or r["value"] is None
                or r["value"] <= -9999
            ):
                continue
            code = int(r["SENSOR_NUM"])
            assert r["units"] == {1: "FEET", 20: "CFS", 21: "FT/SEC"}[code]
            reads.append(
                (
                    site,
                    int(ts.timestamp()),
                    code,
                    r["value"] * 0.3048 ** (3 if code == 20 else 1),
                )
            )
    save("indicators.csv", reads, "site time sensor value_si")
    data = opened("amber31/evalpromotedflgn.zip")
    forecasts = []
    for path in data.namelist():
        a = np.load(io.BytesIO(data.read(path)), allow_pickle=False)
        for day, log in json.loads(str(a["audit"])).items():
            assert abs(log["solver"]["unexplained"]) < log["before"] * 1e-8
            assert (
                abs(log["solver"]["mass_start"] - log["before"] - log["added"])
                < log["before"] * 1e-8
            )
            gauge = next(r for r in log["gauges"] if r["site"] == "381142122015801")
            assert gauge["channel"] == 489 and gauge["hours"] == 25
            for lead, (ec, other) in enumerate(a[day][:119, 463:465], 1):
                forecasts.append(
                    (
                        path.removesuffix("promoted.npz"),
                        day,
                        lead,
                        gauge["observed"],
                        gauge["model"],
                        ec,
                        other,
                    )
                )
    save("hourly.csv", forecasts, "case day lead prior_mean model_mean ec489 ec490")
    data = opened("amber25/water.zip")
    g = json.loads(data.read("gauges.json"))
    obs = dict(g["381142122015801/discharge"])
    es = dict(g["381142122015801/specific_conductance"])
    water = []
    for file in ("dec02.npz", "dec20.npz"):
        a = np.load(io.BytesIO(data.read(file)), allow_pickle=False)
        j = a["id"].tolist().index(489)
        for i, t in enumerate(a["t"]):
            d = dt.datetime.fromtimestamp(int(t), dt.UTC).day
            if (
                t in obs
                and t in es
                and (5 <= d <= 14 if file == "dec02.npz" else 20 <= d <= 25)
            ):
                water.append(
                    (
                        t,
                        d,
                        obs[t],
                        es[t],
                        *map(float, a["q"][i, j]),
                        float(a["v"][i, j]),
                    )
                )
    save("hydraulics.csv", water, "time day observed_q observed_ec up_q down_q volume")
    (HERE / "sources.json").write_bytes((json.dumps(sources, indent=2) + "\n").encode())


if __name__ == "__main__":
    extract(Path(sys.argv[1]))
