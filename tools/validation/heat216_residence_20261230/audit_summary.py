"""Verify cross-study controls, direct-run counts, geography receipts and clocks."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[2]
STUDIES = ("pondflux", "pondmemory", "pondlayers", "donorheat", "donorhour")
DATES = ("08-19", "09-03", "09-18", "10-03", "10-18", "11-02", "11-19")


def read(p):
    return json.loads(p.read_bytes())


def check():
    source = read(ROOT / "pondflux-levels.json")
    common = source["lead"]["all"]
    assert set(source["issues"]) == set(DATES)
    assert common["n"] == 50345
    direct = 0
    for study in STUDIES:
        result = read(ROOT / (study + "-levels.json"))
        check = read(ROOT / (study + "-checks.json"))
        assert len(check) == 3 and not any(x["passes"] for x in check.values())
        for d, x in result["issues"].items():
            meta = x["meta"]
            assert meta["restored"] == source["issues"][d]["meta"]["restored"]
            assert set(meta["ledgers"]) == set(check)
            assert meta["issue"] > meta["cycle"]
            for rec in meta["ledgers"].values():
                assert rec["source"]["array"] == rec["hash"]
                assert rec["budget"]["relative_error"] < 1e-7
                direct += 1
    assert direct == 105
    points = read(ROOT / "thermpulse-checks.json")
    a = points["additional"]["results"]
    earlier = points["earlier"]["results"]
    assert (a["all"]["n"], a["all"]["pairs"]) == (18031, 40)
    assert (earlier["all"]["n"], earlier["all"]["pairs"]) == (50345, 39)
    for x in (a, earlier):
        assert x["all"]["n"] == sum(
            x[k]["n"] for k in ("day_one", "days_2_7", "days_8_14")
        )
    for group, channel, hold in (
        (earlier, common["equal"]["base"], common["equal"]["hold"]),
        (
            a,
            read(ROOT / "pondchannels-checks.json")["primary"]["results"]["all"][
                "equal"
            ]["control"],
            read(ROOT / "pondchannels-checks.json")["primary"]["results"]["all"][
                "equal"
            ]["hold"],
        ),
    ):
        for k, t in (("channel", channel), ("hold", hold)):
            assert abs(group["all"]["equal"][k] - t) < 1e-7
    assert a["changes"]["n"] == 16612 and earlier["changes"]["n"] == 46089
    assert all(
        sum(v["damped"] < min(v["channel"], v["hold"]) for v in a["all"][col].values())
        == n
        for col, n in (("start", 3), ("site", 7))
    )
    unfiltered = read(ROOT / "pondchannels-checks.json")["unfiltered"]["results"]["all"]
    assert unfiltered["n"] == a["all"]["n"] + read(ROOT / "rri-checks.json")["n"]
    timing = read(ROOT / "thermreceipt-checks.json")
    assert not timing["stable"]
    for k, r in timing["arrivals"].items():
        assert (
            r["pairs"] == points[k]["results"]["all"]["pairs"] and r["retrieved"] == 0
        )
    geo = read(ROOT / "pondpaint.json")
    assert sum(v["sample"] for v in geo["pools"].values()) == 6963
    copies = []
    for k in ("pondsites", "pondoutline", "pondpaint"):
        src = BASE / "docs/lab-notebook/snapshots" / ("heat216-" + k + "-20261230")
        d = {
            str(p.relative_to(src)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in src.rglob("*")
            if p.is_file()
        }
        assert d["regions/sf-bay-delta/pool_water.json"] == geo["geometry"]
        copies.append(d)
    assert copies[0] == copies[1] == copies[2]
    print(
        "Checked",
        direct,
        "candidate runs, seven controls and fourteen extended captures.",
    )
    print(
        "Additional water observations", a["all"]["n"], "earlier", earlier["all"]["n"]
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check()
