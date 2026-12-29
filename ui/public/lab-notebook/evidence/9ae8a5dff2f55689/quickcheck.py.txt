"""Independent checks of archived ledgers, launch supports and paired thermal scores."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np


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


def physical():
    budget = read("budget")
    table = budget["table"]["water"]
    assert sum(row["days"] for row in table) == 747
    assert sum(row["mean_in"] * row["days"] for row in table) == 202541000
    water = budget["comparison"]["water"]
    assert water["flagged"] == ["A", "B", "D"]
    assert water["max_fraction_render_difference"] < 0.02
    large = budget["inventory"]["areas"]["1440"]
    v = 0.5 * sum((row["mean_in"] - 2 * row["se"]) * row["days"] for row in table)
    q = (v - large["area"] * (4.0 + 0.01 * 747)) / (86400 * 747)
    assert (
        abs(
            q
            - large["tests"]["combined"]["storage_m"]["4"][
                "minimum_other_outflow_m3_s"
            ][-1]
        )
        < 1.0e-9
    )
    print("Stress residual", round(q, 4), "m3/s from the printed mean rates")
    requests = read("archive")["requests"] + read("outage")["requests"]
    assert len(requests) == 12
    assert [r["rows"] for r in requests if r["parameter"] == "00060"] == [0, 0]
    receipt = read("weather")
    assert len(receipt["files"]) == 8 and receipt["bytes"] < receipt["cap"]
    for c in read("forcing")["cases"].values():
        assert c["supported"] and c["lead_hours"][-1] == 336
        assert [a["resolution"] for a in c["fields"]] == [0.25, 0.5]
        assert all(a["modified_after"] for a in c["fields"])
        assert len(c["lead_hours"]) == 96
        for x in c["series"].values():
            assert np.shape(x) == (96, 2) and np.isfinite(x).all()
    print("Four paired historical weather filesets and two absent flow series checked")


def aggregate(report, method, variant):
    n = 0
    s = 0.0
    for key, case in report["fields"].items():
        if "-00010_" not in key or variant not in case:
            continue
        result = case[variant]
        if "metrics" not in result:
            continue
        state = result["support"]
        assert (
            state["test_ok"] and state["train_ok"] and 0 < state["age_seconds"] <= 3600
        )
        k = state["test_n"]
        row = result["metrics"][method]
        if variant == "primary" and "n_daily" in result:
            assert k == sum(result["n_daily"])
            assert (
                abs(
                    np.sum(np.square(row["daily"]) * np.array(result["n_daily"])) / k
                    - row["rmse"] ** 2
                )
                < 1.0e-5
            )
        n += k
        s += row["rmse"] ** 2 * k
    return n, (s / n) ** 0.5


def compare():
    for k in (
        "archive",
        "outage",
        "clock",
        "budget",
        "weather",
        "forcing",
        "development",
        "transfer",
        "alternate",
        "reserved",
        "audit",
    ):
        assert read(k)["identity"] == digest(k + ".sha256")
    assert read("transfer")["origin"] == digest("development.json")
    assert read("reserved")["origin"] == digest("alternate.json")
    assert read("development")["choices"]["local"]["selected"] == "mixed_relax"
    assert read("development")["choices"]["atmosphere"]["selected"] is None
    assert read("alternate")["choices"]["reference"]["selected"] == "fortnight24"
    assert read("alternate")["choices"]["tidal"]["selected"] == "phase_0.05"
    assert read("alternate")["choices"]["range"]["selected"] is None
    for group, n in (
        ("development", 2655),
        ("alternate", 2655),
        ("transfer", 5285),
        ("reserved", 5285),
    ):
        report = read(group)
        groups = {"primary": report["choices"]} if n == 2655 else report["comparison"]
        for variant, row in groups.items():
            for method, expected in row["pooled"].items():
                count, rmse = aggregate(report, method, variant)
                assert count == n and abs(expected - rmse) < 2.0e-6
    assert all(
        all(a["passes"] for a in row["local"]["against"].values())
        for row in read("transfer")["comparison"].values()
    )
    summary = read("reserved")["comparison"]
    assert summary["primary"]["reference"]["passes_rmse"]
    assert not summary["six_hours"]["reference"]["passes_rmse"]
    exposure = summary["primary"]["sum_abs_deg_h_error"]
    assert exposure["mixed_relax"] < exposure["fortnight24"]
    audit = read("audit")["cases"]
    assert sum(a["models"] for a in audit.values()) == 285
    assert max(a["max_forecast_change"] for a in audit.values()) == 0
    assert audit["372525121584701-00095_2017071500"]["suspect"] == 2
    ec = [
        s["primary"]
        for k, s in read("transfer")["fields"].items()
        if "-00095_" in k and "metrics" in s["primary"]
    ]
    assert (
        len(ec) == 1
        and sum(ec[0]["n_daily"]) == 1101
        and sum(ec[0]["n_daily"][-2:]) == 0
    )
    print(
        "Development and transfer aggregates verified. 285 challenge traces unchanged."
    )


if __name__ == "__main__":
    locks()
    physical()
    compare()
