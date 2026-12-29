"""Separate forecast inputs and verifier files from previously audited CDEC snapshots."""

import os
import tarfile
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import launches
import numpy as np
from catalog import (
    EARLY,
    LATER,
    OLD,
    ORIG,
    ROOT,
    SRC,
    ST,
    content,
    digest,
    iso,
    read,
    save,
    stage,
    stamp,
)

C37 = Path(os.environ["C37"])
C39 = Path(os.environ["C39"])
WORK = ST / "work"
CAL = ORIG + ("2022-04-01", "2023-04-01", "2023-09-01")
RECENT = ("aug19", "sep03", "oct03", "oct18", "nov02", "nov19")
EXPECTED = "f44ec41057ebbacc7d33071f710a538e454ab9d0d0b51cf2d5083c2c612c5c6a"


def recover():
    wanted = {}
    for c in CAL:
        sub, file = (
            ("antecedent", "gauge-records")
            if c[:4] in ("2017", "2022")
            else ("confirmation", "confirm-records")
        )
        doc = read(OLD / (file + ".json"))
        for i in range(9):
            name = c + "-" + str(i)
            r = doc[name]
            assert r["start"] == c and r["file"] == name + ".json"
            assert r["stations"] == SRC[5 * i : 5 * i + 5]
            url = urlsplit(r["url"])
            args = parse_qs(url.query)
            assert url.scheme == "https" and url.hostname == "cdec.water.ca.gov"
            assert args["SensorNums"] == ["100"] and args["dur_code"] == ["E"]
            assert args["Stations"][0].split(",") == r["stations"]
            assert stamp(args["Start"][0]) == stamp(c) - 29 * 86400
            assert stamp(args["End"][0]) == stamp(c) + 14 * 86400
            wanted["./" + sub + "/" + r["file"]] = r
    assert len(wanted) == 63
    if not all((ST / "files" / r["file"]).is_file() for r in wanted.values()):
        archive = ROOT / "input" / "research-archive-b.tgz"
        assert digest(archive) == EXPECTED
        have = set()
        with tarfile.open(archive, "r|gz") as tar:
            for entry in tar:
                if entry.name not in wanted:
                    continue
                assert entry.name not in have and entry.isfile()
                row = wanted[entry.name]
                assert entry.size == row["size"] <= 6500000
                (ST / "files" / row["file"]).write_bytes(
                    tar.extractfile(entry).read(row["size"] + 1)
                )
                have.add(entry.name)
        assert set(wanted) == have
    return wanted


def store(c, train, target, case):
    t = train["t"]
    assert np.all(np.diff(np.r_[t, target["t"]]) == 900)
    assert train["y"].shape == train["first"].shape == (29 * 96 + 1, len(SRC))
    assert target["y"].shape == (len(target["t"]), len(SRC))
    assert np.all(train["y"][np.isfinite(train["y"])] > 0)
    np.savez(WORK / (c + "-train.npz"), **train)
    np.savez(LATER / (c + "-match.npz"), **target)
    return {
        **case,
        "start": iso(t[0]),
        "issue": int(t[-1]),
        "last": iso(target["t"][-1]),
        "n": len(target["t"]),
        "available": {
            k: np.isfinite(train["y"][-96 * k :]).sum(0).tolist()
            for k in [7, 14, 21, 28]
        },
        "count": np.isfinite(target["y"]).sum(0).tolist(),
        "train": content(train),
        "target": content(target),
    }


def dated(c, files):
    labels, details = stage(c, files)
    _shift, name = labels
    assert c == name
    a, b = [dict(np.load(EARLY / (k + ".npz"))) for k in labels]
    for k in ("t", "y"):
        np.testing.assert_array_equal(a[k][-97:], b[k][:97])
    target = dict(np.load(LATER / (c + ".npz")))
    assert content(target) == labels[c]["target"]
    if c in ORIG:
        assert labels[c] == {
            k: v
            for k, v in read(C39 / "catalog.json")["cases"][c].items()
            if k in labels[c]
        }
    train = {k: np.concatenate([a[k][:-97], b[k]]) for k in ("t", "y")}
    train["first"] = train["y"].copy()
    return store(
        c,
        train,
        {k: target[k] for k in ("t", "y")},
        {
            "group": "early" if c in ORIG else "calendar",
            "sources": details,
            "shorter": labels[c],
        },
    )


def recent(c, latest, first):
    ref = read(C37 / "launches.json")["receipts"][c]
    assert launches.stage(c) == ref
    obs = launches.source(c)[2]
    data = dict(np.load(EARLY / (c + "-train.npz")))
    base = dict(np.load(EARLY / (c + "-field.npz")))
    assert content(data) == ref["train"] and content(base) == ref["field"]
    t, y = data["t"], data["y"]
    assert not latest or max(latest) < t[-1]
    # The 2026 archives can contain multiple readings tagged with the same time.
    stats = {
        "prior_times": 0,
        "repeated": 0,
        "borrowed": 0,
        "different": 0,
        "max_abs": 0.0,
    }
    for r, v in zip(t, y):
        if r not in latest:
            latest[r] = first[r] = v
            continue
        old = latest[r]
        stats["prior_times"] += 1
        stats["borrowed"] += int(np.sum(~np.isfinite(v) & np.isfinite(old)))
        both = np.isfinite(old) & np.isfinite(v)
        err = np.abs(old[both] - v[both])
        stats["repeated"] += len(err)
        stats["different"] += int((err > 1e-4).sum())
        stats["max_abs"] = max(stats["max_abs"], float(np.max(err, initial=0)))
        latest[r] = np.where(np.isfinite(v), v, old)
        first[r] = np.where(np.isfinite(first[r]), first[r], v)
    ts = t[-1] + 900 * np.arange(-29 * 96, 1)
    missing = np.full(43, np.nan)
    train = {
        "t": ts,
        "y": np.array([latest.get(r, missing) for r in ts]),
        "first": np.array([first.get(r, missing) for r in ts]),
    }
    assert ts[-1] == ref["issue"]
    with np.load(obs) as z:
        assert ref["names"] == z["names"].tolist()
        np.testing.assert_array_equal(z["t"], ts[-1] + 900 * np.arange(1, ref["n"] + 1))
        target = {"t": z["t"], "y": z["actual"], "held": z["hold"], **base}
    case = store(
        c,
        train,
        target,
        {
            "group": "recent",
            "overlap": stats,
            "source": ref["signatures"],
            "original": ref["train"],
            "baseline": ref["field"],
        },
    )
    for r, v in zip(target["t"], target["y"]):
        assert r not in latest
        latest[r] = first[r] = v
    return case


def main():
    files = recover()
    cases = {c: dated(c, files) for c in CAL}
    first, latest = {}, {}
    for c in RECENT:
        cases[c] = recent(c, latest, first)
    assert all(
        a["issue"] + 900 * a["n"] < b["issue"]
        for a, b in zip(cases.values(), list(cases.values())[1:])
    )
    save("archive", {"cases": cases, "stations": SRC, "archive": EXPECTED})
    print("calendar, recent cases", len(CAL), len(RECENT))


if __name__ == "__main__":
    main()
