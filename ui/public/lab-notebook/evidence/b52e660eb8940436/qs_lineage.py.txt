"""Correct the original archive's duration handling while keeping every first seal."""

import re
import sys

import numpy as np
from tg_data import SITES, archive

from qs_assemble import event, link, original, unpack
from qs_source import CACHE, HERE, ORIG, TS, YEARS, check, digest, protocol, read, save

EXTRA = {
    "lineage-plan.md": "fc0c2add62496ae57f4db4ad4214bd75a95e7bd48f6f7141ccd6905529c9eda2"
}
DIRECT = ("FTA", "FOW", "GRL")
INACTIVE = ("KWK", "BND")


def inventory():
    dates = {}
    for label in SITES:
        s = label[:3]
        p = ORIG / f"station-{s}.bin"
        t = p.read_text().splitlines()
        rows = []
        for i, line in enumerate(t):
            if "TEMPERATURE, WATER" not in line:
                continue
            plain = " ".join(
                " ".join(re.sub("<[^>]+>", "", a) for a in t[i + 1 : i + 25]).split()
            )
            pattern = r"25 \((event|hourly|daily)\).*?(\d\d/\d\d/\d{4}) to (present|\d\d/\d\d/\d{4})"
            match = re.search(pattern, plain)
            if match:
                rows.append(list(match.groups()))
        dates[s] = rows
    for s in INACTIVE:
        assert any(
            k == "event" and end != "present" and int(end[-4:]) < 2023
            for k, _, end in dates[s]
        )
    for s in (*DIRECT, "FRA"):
        assert any(k == "event" and end == "present" for k, _, end in dates[s])
    return dates


def lineage():
    check()
    calls = sorted(p.name for p in CACHE.glob("*.receipt"))
    assert len(calls) == 5 and all("2023" in k for k in calls)
    save(
        "lineage",
        {
            "host_plans": EXTRA,
            "station_periods": inventory(),
            "requests": calls,
            "first_seal": digest(HERE / "pre.json"),
            "archive_queries": read("source-2023", TS)["receipts"],
            "method": digest(HERE / "qs_lineage.py"),
        },
        True,
    )


def assemble(y):
    assert y in YEARS
    t, raw, flags = archive(y)
    h = np.full((1921, 9), np.nan)
    e = np.full((7684, 9), np.nan)
    ht = np.full(h.shape, "none", dtype="U12")
    et = np.full(e.shape, "none", dtype="U12")
    eligible = np.zeros(9, bool)
    records = original(y)
    output = {}
    for i, name in enumerate(SITES):
        s = name[:3]
        rows = records[s]
        item = {}
        if s in DIRECT:
            e[:, i], et[:, i], report = unpack(rows, s, y, "E")
            h[:, i] = e[3::4, i]
            ht[:, i] = et[3::4, i]
            item["original"] = "event hour subset"
            item["event"] = report
        else:
            h[:, i], ht[:, i], report = unpack(rows, s, y, "H")
            item.update(original="hourly", hourly=report)
        if s == "FRA" or (y == 2023 and s in (*INACTIVE, *DIRECT)):
            receipt, ed = event(s, y)
            seq, tags, report = unpack(ed, s, y, "E")
            item.update(retrieved=report, receipt=receipt)
            if s in DIRECT:
                exact = np.isfinite(seq) & np.isfinite(e[:, i])
                diff = abs(seq - e[:, i])
                item["repeat"] = {
                    "paired": exact.sum(),
                    "different": (diff > 1e-10).sum(),
                    "extra": (np.isfinite(seq) & ~np.isfinite(e[:, i])).sum(),
                    "status_changes": (tags != et[:, i]).sum(),
                }
            elif s == "FRA":
                e[:, i], et[:, i] = seq, tags
            else:
                assert not ed
        if s in (*DIRECT, "FRA"):
            lags, ok = link(h[:-1, i], e[:-4, i])
            eligible[i] = (
                ok
                and not np.any(et[:, i] == "conflict")
                and not np.any(ht[:, i] == "conflict")
            )
            item.update(lag=lags, accepted=bool(eligible[i]))
        output[s] = item
    np.testing.assert_array_equal(h[:-1].reshape(80, 24, 9).transpose(0, 2, 1), raw)
    np.testing.assert_array_equal(
        (ht[:-1] == "flagged").reshape(80, 24, 9).transpose(0, 2, 1), flags
    )
    return t, h, e, ht, et, eligible, output


def seal():
    lineage()
    assert not (HERE / "evaluated.json").exists()
    files = {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()}
    d = protocol()
    d["host_plans"].update(EXTRA)
    d["inputs"].update(
        {"SCR/" + p.name: digest(p) for p in sorted(CACHE.iterdir()) if p.is_file()}
    )
    save("evaluated", {"files": files, **d}, True)


if __name__ == "__main__":
    if sys.argv[1:] == ["record"]:
        lineage()
    elif sys.argv[1:] == ["seal"]:
        seal()
    else:
        raise RuntimeError("record or seal")
