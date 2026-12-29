"""Decode only explicitly named, dated flow fields and verify the live parser."""

import csv
import io
import sys
from datetime import UTC, datetime
from functools import lru_cache
from zipfile import ZipFile

import numpy as np
from fdmr_adapters import cnrfc

from gridley_sources import (
    CACHE,
    CFS,
    DATES,
    GATES,
    OPEN,
    H,
    digest,
    issue,
    read,
    save,
    time0,
)

PRODUCTS = ("det", "ensemble")


def groups(action):
    if action == "open":
        return OPEN
    if action == "winter":
        from seal_gridley import check

        check()
        return ("winter",)
    raise ValueError(action)


def decode(group, start, kind, basin="FeatherYuba"):
    assert start in DATES[group]
    d = read("issued-" + group)[start + "-" + kind]
    path = CACHE / d["path"]
    assert digest(path) == d["sha256"]
    time = time0(start)
    nominal = time - 20 * H
    prefix = issue(start)
    assert int(cnrfc.issue_time(prefix)) == nominal
    stamp = d["modified"]
    info = {
        "issue": nominal,
        "launch": time,
        "modified": stamp,
        "status": d["status"],
        "sha256": d["sha256"],
    }
    if d["status"] != 200 or not stamp or not nominal < stamp <= time:
        return {}, dict(info, reason="source or clock")
    with ZipFile(path) as z:
        [name] = z.namelist()
        assert (
            name.startswith(prefix + "_" + basin + "_")
            and z.getinfo(name).file_size <= 65000000
        )
        with io.TextIOWrapper(z.open(name), encoding="utf-8-sig") as f:
            source = csv.reader(f)
            labels, types = next(source), next(source)
            assert labels[0] == "GMT" and len(types) == len(labels)
            positions = {
                k: [j for j, s in enumerate(labels) if s == k and types[j] == "QINE"]
                for k in GATES
            }
            info["columns"] = {k: len(v) for k, v in positions.items()}
            info["unique"] = sorted(set(labels[1:]))
            result = {
                k: np.full((337, len(v)), np.nan) for k, v in positions.items() if v
            }
            flags = []
            stamps = set()
            for row in source:
                if not row or not row[0].strip():
                    continue
                assert len(row) == len(labels)
                h = datetime.fromisoformat(row[0]).replace(tzinfo=UTC).timestamp()
                assert h not in stamps and h % H == 0
                stamps.add(h)
                lead = int((h - time) // H)
                if not 0 <= lead <= 336:
                    continue
                for k, q in result.items():
                    ix = positions[k]
                    v = np.array(
                        [
                            float(row[j]) * 1000 * CFS
                            if row[j].strip() not in ("M", "NA", "N/A", "")
                            else np.nan
                            for j in ix
                        ]
                    )
                    if np.any(v < 0):
                        flags.append([k, lead, int((v < 0).sum())])
                        v[v < 0] = np.nan
                    q[lead] = v
            info["negative"] = flags
            info.update(
                first=min(stamps),
                last=max(stamps),
                n=len(stamps),
                hours={
                    k: int(np.isfinite(v[1:]).all(1).sum()) for k, v in result.items()
                },
            )
    if kind == "det":
        token, provider = cnrfc.parse(path.read_bytes(), GATES)
        assert token == prefix
        for k, q in result.items():
            assert q.shape == (337, 1)
            flow = {item.t: item.value for item in provider[k]}
            aligned = np.array([flow.get(time + H * j, np.nan) for j in range(337)])
            aligned[aligned < 0] = np.nan
            np.testing.assert_allclose(
                aligned, q[:, 0], equal_nan=True, atol=1e-9, rtol=0.0
            )
    return result, info


def build(group):
    reports = {}
    arrays = {}
    for start in DATES[group]:
        assert time0(start) - 20 * H == cnrfc.issue_time(issue(start))
        for kind in PRODUCTS:
            result, notes = decode(group, start, kind)
            reports[start + "-" + kind] = notes
            for k, w in result.items():
                arrays[start + "-" + kind + "-" + k] = w
            print(
                start,
                kind,
                notes.get("columns"),
                notes.get("hours"),
                notes.get("reason"),
                flush=True,
            )
    save("clock-" + group, reports)
    np.savez_compressed(CACHE / f"forecasts-{group}.npz", **arrays)


@lru_cache
def inspected(group):
    return dict(np.load(CACHE / f"forecasts-{group}.npz", allow_pickle=False))


def product(group, start, kind, station="GRIC1"):
    assert (
        group in DATES
        and start in DATES[group]
        and kind in PRODUCTS
        and station in GATES
    )
    return (
        inspected(group)
        .get(start + "-" + kind + "-" + station, np.full((337, 1), np.nan))
        .copy()
    )


if __name__ == "__main__":
    for group in groups(sys.argv[1]):
        build(group)
