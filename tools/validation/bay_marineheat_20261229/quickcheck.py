"""Audit the fixed thermal forecast pairs on all gauges and all clocks."""

import json
from hashlib import sha256
from math import sqrt
from pathlib import Path


def read(name):
    return json.loads(Path(name + ".json").read_bytes())


def digest(path):
    f = Path(path)
    assert f.name == path
    b = f.read_bytes()
    if f.suffix in (".py", ".md", ".json", ".sha256"):
        b = b.replace(b"\r\n", b"\n")
    return sha256(b).hexdigest()


def locks():
    manifests = sorted(Path().glob("*.sha256"))
    for file in manifests:
        for line in file.read_text().splitlines():
            h, name = line.split("  ", 1)
            assert digest(name) == h, name
    print(len(manifests), "registered manifests verified")


def verify(book, group):
    q = read(book)
    assert q["freeze"] == digest("core.sha256")
    assert q["identity"] == digest(book + ".sha256")
    assert q["response"]["max_depth_error_m"] < 1.0e-12
    t = q["families"][group]
    rows = [cases for issue in t["records"].values() for cases in issue.values()]
    assert len(rows) == 8 and len(t["archive"]) == 4
    n = 0
    for stress in rows[0]:
        selected = []
        for series in rows:
            test = series[stress]
            if test["support"]["eligible"]:
                assert (
                    test["checks"]["traces"] == 39
                    and test["checks"]["max_change_C"] == 0
                )
                assert abs(test["checks"]["max_imbalance_C"]) < 1.0e-8
            if "errors" in test:
                assert test["support"]["eligible"] and test["support"]["score"]
                selected.append(test)
                n += 1
        for name, row in t["totals"][stress].items():
            cuts = [case["errors"][name] for case in selected]
            records = sum(r["n"] for r in cuts)
            assert (
                records == row["n"]
                and abs(sqrt(sum(r["sse"] for r in cuts) / records) - row["rmse"])
                < 1.0e-7
            )
            if stress == "primary":
                for k, x in row["degree"].items():
                    observed = sum(
                        abs(c["exposure"][k] - c["errors"][name]["degree"][k])
                        for c in selected
                    )
                    assert abs(x - observed) < 1.0e-6
    primary = t["totals"]["primary"]
    for comparison in t["comparisons"].values():
        assert comparison["passed"] == all(comparison["checks"].values())
        delta = (
            primary[comparison["name"]]["rmse"] - primary[comparison["base"]]["rmse"]
        )
        assert abs(delta - comparison["stress"]["primary"]) < 1.0e-7
    print(
        book,
        group,
        n,
        "scored site / clock cases",
        primary["slow"]["n"],
        "primary readings",
    )
    return t


def verify_calendar():
    rr = read("july")["records"]
    assert len(rr) == 8 and all(
        q["complete"] and q["status"] == 200 and q["bytes"] <= 5_000_000 for q in rr
    )
    for case in read("weather")["cases"].values():
        h = case["lead_hours"]
        assert len(h) == 96 and sorted(set(h)) == h and h[-1] == 336
        assert len(case["fields"]) == 2 and all(
            p["modified_after"] for p in case["fields"]
        )
    for scope in read("typed")["years"].values():
        for row in scope.values():
            assert (
                row["changed_before_serialization"] == ["locations"]
                and not row["after_serialization"]
            )
            assert row["largest_offset_s"] <= 90
    for mesh in read("excursion")["grids"].values():
        assert (
            mesh["paths"]["9414290"]["projected"]["cost"]
            < mesh["paths"]["9414750"]["projected"]["cost"]
        )
        assert not mesh["paths"]["11169750"]["supported"]
        assert not mesh["paths"]["372525121584701"]["supported"]
    print(
        "Four July weather issues, eight NOAA receipts, four USGS clocks and all three meshes"
    )


if __name__ == "__main__":
    locks()
    verify_calendar()
    dev = verify("baseline", "creek")
    fall = verify("baseline", "piers")
    summer = verify("warm", "creek")
    piers = verify("independent", "piers")
    assert dev["comparisons"]["slow-fortnight24"]["stress"]["primary"] < 0
    assert summer["comparisons"]["slow-fortnight24"]["wins"] == 0
    assert not fall["comparisons"]["ocean-slow"]["passed"]
    assert piers["comparisons"]["ocean-slow"]["passed"]
    assert (
        piers["totals"]["primary"]["ocean"]["rmse"]
        > piers["totals"]["primary"]["short"]["rmse"]
    )
    print("Adverse summer reversal and failed cross-season checks retained")
