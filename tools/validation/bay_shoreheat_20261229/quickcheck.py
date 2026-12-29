"""Verify the frozen transfer, all paired means and the mapped branch contrast."""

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


def support():
    q = read("water")
    assert len(q["records"]) == 8
    assert all(v["status"] == 200 and v["bytes"] <= 5_000_000 for v in q["records"])
    x = read("geometry")
    for grid in x["grids"].values():
        for f in grid["fields"].values():
            sites = f["sites"]
            for pier in ("9414290", "9414750"):
                assert sites[pier]["wet_phases"] == 16
            a, b = sites["11169750"], sites["372525121584701"]
            assert a["wet_phases"] == b["wet_phases"] == 0
            assert (
                50 < a["nearest"]["distance_m"] < 51
                and 684 < b["nearest"]["distance_m"] < 685
            )
    x = read("corridor")["sites"]["372525121584701"]["masks"]
    assert x["mapped"]["line_fraction"] < 0.2 and x["central"]["line_fraction"] < 0.25
    assert all(item["path"]["plain"]["length_m"] >= 981 for item in x.values())
    print(
        "Two wet pier gauges, two unresolved slough gauges, five candidate feeder paths"
    )


def verify(book, stage):
    x = read(stage)
    assert x["core"] == digest("physics.sha256")
    assert x["plan"] == {"controls": "short", "physics": "slow"}
    v = book[stage]["validation"]
    assert v["largest_error"] < 1.0e-6 and v["largest_heat_imbalance_C"] < 1.0e-8
    rows = [item for issue in x["results"].values() for item in issue.values()]
    assert len(rows) == 8
    assert all(
        k["checks"]["hidden_C"] == 0
        for item in rows
        for k in item.values()
        if k["support"]["eligible"]
    )
    for stress in rows[0]:
        for method, stats in x["totals"][stress].items():
            runs = [s[stress]["errors"][method] for s in rows if "errors" in s[stress]]
            n = sum(w["n"] for w in runs)
            assert (
                n == stats["n"]
                and abs(sqrt(sum(w["sse"] for w in runs) / n) - stats["rmse"]) < 1.0e-7
            )
    chosen = book[stage]["checks"]["slow"]
    assert not chosen["all"] and chosen["stresses"]["primary"] < 0
    primary = x["totals"]["primary"]
    print(
        stage,
        primary["short"]["n"],
        "temperatures",
        primary["short"]["rmse"],
        "to",
        primary["slow"]["rmse"],
    )


if __name__ == "__main__":
    locks()
    support()
    audit = read("audit")
    verify(audit, "development")
    verify(audit, "transfer")
    assert audit["transfer"]["checks"]["slow"]["season"]["2017"] > 0
    print("Spring transfer loss retained")
