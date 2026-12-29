"""Recompute public water-temperature scores and verify the chronology of the extra weather."""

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


def verify_weather():
    first = read("weather")
    last = read("additional")
    assert first["files"][-1]["status"] == 404
    assert len(first["files"]) == 6 and len(last["files"]) == 3
    seen = first["files"] + last["files"]
    assert len({r["url"] for r in seen}) == 9
    assert sum(r["bytes"] for r in seen) == last["cumulative_bytes"] <= 350000000
    cases = read("forcing")["cases"]
    assert [k for k, r in cases.items() if not r["supported"]] == [
        "2017031500",
        "2017032900",
    ]
    cases.update(read("wednesday")["cases"])
    for data in cases.values():
        lead = data["lead_hours"]
        assert data["supported"] and all(v["modified_after"] for v in data["fields"])
        assert lead[-1] == 336 and len(lead) == 96
        assert max(b - a for a, b in zip([0] + lead, lead)) <= 6
    print("Initial coverage 2 of 4, supplemental coverage 4 of 4, retrospective only")


def verify(doc, key):
    book = read(key)
    cases = [case for period in doc for case in read(period)["issues"].values()]
    assert len(cases) == 4
    checks = [v["checks"] for c in cases for v in c["scenarios"].values()]
    assert len(checks) == book["audit"]["paired"] == 40
    assert all(v["max_change"] == 0 for v in checks)
    assert sum(v["traces"] for v in checks) == book["audit"]["traces"]
    rows = [v for c in cases for v in c["scenarios"]["primary"]["sites"].values()]
    assert len(rows) == 8
    assert sum(x["support"]["test_n"] for x in rows) == 10699
    assert all(r["eligible"] and r["degree_hours"]["above24"] == 0 for r in rows)
    for method, aggregate in book["totals"]["pooled"].items():
        data = [r["methods"][method] for r in rows if method in r["methods"]]
        n = sum(r["n"] for r in data)
        assert n == aggregate["n"]
        rmse = sqrt(sum(r["sse"] for r in data) / n)
        assert abs(rmse - aggregate["rmse"]) < 1.0e-7
        for r in data:
            assert abs(r["mean_sse"] + r["within_sse"] - r["sse"]) < 1.0e-6
            assert abs(r["sse"] / r["n"] - r["bias"] ** 2 - r["demeaned"] ** 2) < 1.0e-6
            assert sum(r[p]["n"] for p in ("first", "middle", "late")) == r["n"]
        for edge in ("hot", "cold", "above24"):
            total = sum(
                abs(
                    r["methods"][method]["degree_hours"][edge] - r["degree_hours"][edge]
                )
                for r in rows
                if method in r["methods"]
            )
            assert abs(total - aggregate["abs_degree_error"][edge]) < 1.0e-6
    assert book["best_simple"] == "last"
    assert book["comparisons"]["week-mixed_relax"]["overall"]["worst"] > 0.1
    assert all(
        r["contrast"]["delta"] > 0
        for r in book["comparisons"]["exchange-same48"]["by_season"].values()
    )
    print(
        key,
        book["audit"]["traces"],
        "masked trajectories, 10,699 observed quarter hours",
    )


if __name__ == "__main__":
    locks()
    verify_weather()
    verify(("autumn", "spring"), "report")
    verify(("autumn", "repeated"), "review")
    assert read("report")["totals"]["autumn"] == read("review")["totals"]["autumn"]
    assert (
        read("review")["comparisons"]["pair-mixed_relax"]["by_season"]["spring"][
            "paired"
        ]["delta"]
        > 0
    )
