"""Use the earlier five summer thermometer archives without new station calls."""

import json
import os
import sys
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch

import collect_spawn
import mt_data
import prepare_spawn
from mt_data import BIO, TS, digest
from prepare_spawn import SITES, TIDX

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MT = HERE.parent / "bay_thermal_weeks_20261229"
PLANS = {
    "concurrent-plan.md": "822214a21905b2edd252a663fd35c50a6095a37415d6df1134b770714393f609",
    "delay-plan.md": "90a02664a60f4c3cd7882bccc29a9a36c5fca20936f8417aa9a57ccbee638432",
    "deletion-plan.md": "0cf16ec5913847e877069bf9c8717f2a70befdf0bde09374ec4ceb283e4eacd5",
    "limits-plan.md": "6b925808dcb5433a8d67ffb44e948069d0309e51d3fc33fbc227de830f97c7e9",
    "memory-plan.md": "0f851a47e90423a35660258a0e6b85ad8351587285ee3afe37a97f283b134086",
    "patterns-plan.md": "9b2e0358d25281b531947546c5f8205d7de87f10bf95f8c502467df4b59c1462",
    "warm-plan.md": "6a0bb47e827aaf595d8859cef446eafb53468652fe9704b90547d97a3342233a",
    "week-plan.md": "f72601ccc8284528621a9feed4278c6979b65b226308a0090174ba158dbdbf0a",
}
YEARS = (2021, 2022, 2023, 2024, 2026)


def save(k, data, immutable=False):
    raw = (
        json.dumps(data, allow_nan=False, indent=1, default=lambda a: a.tolist()) + "\n"
    )
    path = HERE / (k + ".json")
    if path.exists() and immutable:
        assert raw == path.read_text(), k
        return
    path.write_text(raw)


def read(k):
    return json.loads((HERE / (k + ".json")).read_bytes())


def inputs():
    d = mt_data.inputs()
    for y in YEARS[:2]:
        name = f"water-{y}.npz"
        r = mt_data.read(f"riffle-{y}", BIO)["H"]
        d["BIOCACHE/" + r["cache"]] = r["sha256"]
        d["TS/" + name] = mt_data.read("receipts", TS)["separate"][name]
    for k, h in d.items():
        root, path = k.split("/")
        assert digest(Path(os.environ[root]) / path) == h
    return d


def deps():
    d = mt_data.deps()
    files = [
        MT / "mt_data.py",
        MT / "mt_compare.py",
        MT / "mt_predict.py",
        MT / "chosen.json",
        MT / "pre.json",
    ]
    files.extend(BIO / f"riffle-{y}.json" for y in YEARS[:2])
    files.extend(MT / f"forecast-{y}.json" for y in YEARS[2:])
    d.update({p.relative_to(ROOT).as_posix(): digest(p) for p in files})
    return d


def protocol():
    return {
        "dependencies": deps(),
        "inputs": inputs(),
        "host_plans": PLANS,
        "sites": SITES,
    }


def seal(k):
    assert not (HERE / (k + ".json")).exists()
    files = {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()}
    save(k, {"files": files, **protocol()})


def check(k):
    d = read(k)
    assert d == d | protocol()
    for name, h in d["files"].items():
        assert digest(HERE / name) == h, name


@lru_cache
def archive(y):
    assert y in YEARS
    with patch.object(collect_spawn, "CACHE", Path(os.environ["BIOCACHE"])):
        t, d, f = prepare_spawn.records(y)
    assert d.shape[0] == 80
    return t, d[:, TIDX, :], f[:, TIDX, :]


if __name__ == "__main__":
    if sys.argv[1:] == ["pre"]:
        seal("pre")
    elif sys.argv[1:] == ["end"]:
        check("pre")
        seal("evaluated")
    elif sys.argv[1:] == ["check"]:
        check("pre")
    else:
        raise RuntimeError("pre, end or check")
