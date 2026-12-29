"""Recover only the 2017–18 historical conductance windows and seal earlier observations."""

import json
import os
import tarfile
from collections import Counter
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import numpy as np
from cutoff import digest, save
from engine import content

ROOT = Path(os.environ["RESEARCH"])
ST = Path(os.environ["ST"])
OLD = Path(os.environ["OLD"])
EARLY = ST / "form"
LATER = ST / "proof"
TRACE = ST / "trace"
ORIG = ("2017-04-01", "2017-09-01", "2018-04-01", "2018-09-01")
SRC = [
    "OH4",
    "VCU",
    "OBI",
    "MDM",
    "PPT",
    "PCT",
    "CSE",
    "EMM",
    "ANH",
    "JER",
    "HOL",
    "MAL",
    "GZL",
    "HUN",
    "BDL",
    "MSL",
    "NSL",
    "SSI",
    "TSL",
    "RVB",
    "LIB",
    "GSS",
    "SRH",
    "FAL",
    "DSJ",
    "TRN",
    "VIC",
    "WCI",
    "ORI",
    "ORM",
    "ORX",
    "UNI",
    "OLD",
    "TWA",
    "DGL",
    "GLE",
    "GLC",
    "MRU",
    "MTB",
    "TPP",
    "MSD",
    "SJG",
    "RRI",
]
assert len(set(SRC)) == 43
DAY = 96
ND = 15 * DAY
NF = 14 * DAY


def read(p):
    return json.loads(Path(p).read_bytes())


def stamp(s):
    return int(
        datetime.strptime(s, "%Y-%m-%d %H:%M" if " " in s else "%Y-%m-%d")
        .replace(tzinfo=UTC)
        .timestamp()
        + 8 * 3600
    )


def iso(t):
    return datetime.fromtimestamp(int(t), UTC).isoformat()


def reference():
    expected = {}
    for date in ORIG:
        sub, file = (
            ("antecedent", "gauge-records")
            if date.startswith("2017")
            else ("confirmation", "confirm-records")
        )
        doc = read(OLD / (file + ".json"))
        for i in range(9):
            name = date + "-" + str(i)
            r = doc[name]
            assert r["start"] == date and r["file"] == name + ".json"
            assert r["stations"] == SRC[5 * i : 5 * i + 5]
            url = urlsplit(r["url"])
            args = parse_qs(url.query)
            assert url.scheme == "https" and url.hostname == "cdec.water.ca.gov"
            assert args["SensorNums"] == ["100"] and args["dur_code"] == ["E"]
            assert args["Stations"][0].split(",") == r["stations"]
            assert stamp(args["Start"][0]) == stamp(date) - 29 * 86400
            assert stamp(args["End"][0]) == stamp(date) + 14 * 86400
            expected["./" + sub + "/" + r["file"]] = r
    return expected


def recover():
    wanted = reference()
    archive = ROOT / "input" / "research-archive-b.tgz"
    have = {}
    if all((ST / "files" / r["file"]).is_file() for r in wanted.values()):
        return wanted
    assert (
        digest(archive)
        == "f44ec41057ebbacc7d33071f710a538e454ab9d0d0b51cf2d5083c2c612c5c6a"
    )
    with tarfile.open(archive, "r|gz") as tar:
        for entry in tar:
            if entry.name not in wanted:
                continue
            assert entry.name not in have and entry.isfile()
            row = wanted[entry.name]
            assert entry.size == row["size"] <= 6500000
            payload = tar.extractfile(entry).read(row["size"] + 1)
            assert sha256(payload).hexdigest() == row["sha256"]
            (ST / "files" / row["file"]).write_bytes(payload)
            have[entry.name] = True
    assert set(have) == set(wanted)
    return wanted


def stage(date, files):
    start = stamp(date) - 29 * 86400
    time = start + np.arange(43 * DAY + 1) * 900
    data = np.full((len(time), 43), np.nan)
    keep = np.zeros(data.shape, dtype=bool)
    metadata = {}
    mask = Counter()
    index = set()
    labels = {}
    for entry in files.values():
        if entry["start"] != date:
            continue
        file = ST / "files" / entry["file"]
        assert digest(file) == entry["sha256"] and file.stat().st_size == entry["size"]
        doc = read(file)
        assert len(doc) == entry["n"]
        metadata[file.name] = {
            "sha256": entry["sha256"],
            "rows": len(doc),
            "archive_at": iso(entry["at"]),
        }
        for x in doc:
            assert x["stationId"] in entry["stations"] and x["SENSOR_NUM"] == 100
            assert x["durCode"] == "E" and x["units"] in ("uS/cm", "µS/cm")
            t = stamp(x["obsDate"])
            if t < start or t > time[-1]:
                continue
            if (t - start) % 900:
                mask["off_grid"] += 1
                continue
            r = (t - start) // 900
            j = SRC.index(x["stationId"])
            if (r, j) in index:
                raise ValueError(f"ambiguous {r} {j}")
            index.add((r, j))
            try:
                v = float(x["value"])
            except (ValueError, TypeError):
                v = np.nan
            if not np.isfinite(v) or v <= 0:
                mask["not_positive"] += 1
                continue
            flag = str(x.get("dataFlag") or "").strip()
            mask[flag or "clear"] += 1
            data[r, j] = v
            keep[r, j] = not flag
    assert len(metadata) == 9
    for shift in (0, 14):
        split = ND + shift * DAY
        issue = int(time[split])
        case = iso(issue)[:10]
        assert issue == stamp(date) - (14 - shift) * 86400

        def subset(section):
            v = data[section]
            return {"t": time[section], "u": v, "y": np.where(keep[section], v, np.nan)}

        prior = subset(slice(split - ND, split + 1))
        later = subset(slice(split + 1, split + 1 + NF))
        assert (
            len(prior["t"]) == ND + 1
            and prior["t"][-1] == issue
            and later["t"][0] == issue + 900
            and len(later["t"]) == NF
        )
        np.savez(EARLY / (case + ".npz"), **prior)
        np.savez(LATER / (case + ".npz"), **later)
        labels[case] = {
            "first": iso(prior["t"][0]),
            "end": issue,
            "last": iso(later["t"][-1]),
            "kind": "original" if shift == 14 else "prior",
            "archive": date,
            "train": content(prior),
            "target": content(later),
        }
    return labels, {"inputs": metadata, "flags": dict(mask)}


def main():
    wanted = recover()
    cases = {}
    sources = {}
    for date in ORIG:
        batch, details = stage(date, wanted)
        sources[date] = details
        cases.update(batch)
    windows = {
        c: set(range(r["end"] + 900, r["end"] + 900 * (NF + 1), 900))
        for c, r in cases.items()
    }
    for c, clocks in windows.items():
        assert not any(clocks & other for name, other in windows.items() if name != c)
        end = cases[c]["end"]
        hist = set(range(end - ND * 900, end + 1, 900))
        cases[c]["earlier_targets"] = {
            d: len(hist & v) for d, v in windows.items() if hist & v
        }
    save("catalog", {"cases": cases, "stations": SRC, "sources": sources})


if __name__ == "__main__":
    main()
