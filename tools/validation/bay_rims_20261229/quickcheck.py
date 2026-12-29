"""Independent checks of shared masks, signed errors and the registered gain rule."""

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


def verify_levels(report, data, key, bands):
    labels = data[key + "_models"].tolist()
    assert report["sites"] == data[key + "_sites"].tolist()
    baseline = {}
    for band in bands:
        title = key + "_" + band
        n = data[title + "_n"]
        sums = data[title + "_squared"]
        total = n.sum(0)
        detail = report["principal"]["bands"][band]["metrics"]
        np.testing.assert_array_equal(total, detail["pairs"])
        for field, name in (("squared", "rmse"), ("sum", "bias"), ("absolute", "mae")):
            value = data[title + "_" + field].sum(0) / total[:, None]
            if field == "squared":
                value = np.sqrt(value)
            for i, label in enumerate(labels):
                np.testing.assert_allclose(
                    value[:, i], detail["models"][label][name], rtol=0.0, atol=1.0e-10
                )
        baseline[band] = np.sqrt(sums.sum(0) / total[:, None])
        if band == "whole":
            deleted = np.sqrt((sums.sum(0) - sums) / (total - n)[:, :, None]).mean(1)
    for name, verdict in report["principal"]["decisions"].items():
        if not verdict["supported"]:
            continue
        a, b = [labels.index(x) for x in name.split("_vs_")]
        ratios = {k: v[:, a].mean() / v[:, b].mean() - 1 for k, v in baseline.items()}
        worst = max(max(v[:, a] / v[:, b] - 1.0) for v in baseline.values())
        change = deleted[:, a] - deleted[:, b]
        ok = bool(
            max(ratios[k] for k in ("whole", "week2")) <= -0.01
            and max(ratios[k] for k in ("short", "day14")) <= 0.0
            and worst <= 0.05
            and max(change) < 0.0
        )
        assert ok == verdict["gain_test"], name
        np.testing.assert_allclose(
            [min(change), max(change)],
            verdict["deletion_range_m"],
            rtol=0.0,
            atol=1.0e-10,
        )
    means = baseline["whole"].mean(0)
    print(
        key,
        "station RMS, cm",
        {k: round(100 * v, 3) for k, v in zip(labels, means, strict=True)},
    )


def verify_meter(report, data, key, bands):
    labels = data[key + "_models"].tolist()
    for band in bands:
        title = key + "_" + band
        n = data[title + "_n"]
        counts = int(n.sum())
        summary = report["history"][band]
        starts = int((n > 0).sum())
        assert (summary["starts"], summary["pairs"]) == (starts, counts)
        if starts < 4:
            assert "models" not in summary
            continue
        table = summary["models"]
        assert summary["active"] == data[title + "_active"].sum()
        for field, name in (
            ("squared", "rmse"),
            ("sum", "flood_bias"),
            ("absolute", "mae"),
            ("wrong", "wrong"),
        ):
            value = data[title + "_" + field].sum(0)
            if field != "wrong":
                value = value / counts
            if field == "squared":
                value = np.sqrt(value)
            np.testing.assert_allclose(
                value, [table[k][name] for k in labels], rtol=0.0, atol=1.0e-10
            )
    for proposal, verdict in report["decisions"].items():
        if not verdict["eligible"]:
            continue
        changes = verdict["changes"]
        checks = verdict["sensitivities"]
        count = verdict["wrong_change"]
        ok = bool(
            max(changes[k] for k in ("whole", "week2")) <= -0.01
            and count <= 0
            and max(changes[k] for k in ("short", "day14")) <= 0.0
            and "early" in checks
            and max(checks.values()) < 0.0
        )
        assert ok == verdict["passes"], proposal
    return "models" in report["history"]["whole"]


def score():
    meta = read("issue-sums")
    assert digest(meta["file"]) == meta["sha256"]
    data = np.load(meta["file"], allow_pickle=False)
    tested = 0
    total = 0
    for key, h in meta["reports"].items():
        assert digest(key + ".json") == h
        report = read(key)
        if key.startswith("levels-"):
            verify_levels(report, data, key, meta["bands"])
        else:
            total += 1
            tested += verify_meter(report, data, key, meta["bands"])
    assert len(meta["reports"]) == 17 and (tested, total) == (10, 14)
    print(tested, "supported meter records of", total)


def geometry():
    loc = read("location")["active"]
    assert loc["passed"] and all(x["centre_rank"] == 13 for x in loc["recovered"])
    direct = read("overlap")["cases"]
    connected = read("channels")["cases"]
    for name in ("full", "original", "cavity", "sleeve"):
        report = read("edges-" + name)
        assert report["eligible"] == (name != "original")
        assert connected[name]["discrepancy_m2"] < 0.1
        assert connected[name]["preserved"] == (name != "original")
        assert direct[name]["passes"] == (name in ("full", "sleeve"))
        if name in ("cavity", "sleeve"):
            data = read("volume-" + name)
            assert data["passing"] and data["after_error"] < 1.0e-8
            for field in ("prior", "conservative"):
                for panel in data[field]["budget"].values():
                    assert max(panel["budget"]["errors"].values()) < 1.0e-7
    for row in read("aerial")["cases"].values():
        if row["eligible"]:
            assert row["date_complete"] and row["valid_fraction"] > 0.95
            assert all(
                v["wet"]["fraction"][1] - v["dry"]["fraction"][1] >= 0.15
                for v in row["groups"].values()
            )
    print("Exact support verified. Centroid and imagery limits retained.")


def dynamics():
    settings = read("signals")
    count = 0
    for year in settings["epochs"]:
        for key in (*settings["fixed"], *settings["variable"]):
            suffix = year + "-" + key
            trial = read("trial-" + suffix)
            assert trial["admissible"] and trial["lock"] == settings["lock"]
            assert digest(trial["file"]) == trial["sha256"]
            if key in settings["variable"]:
                q = trial["closure"]
                assert q["passing"] and len(q["iterations"]) <= 30
                assert max(m["residual"] for m in q["iterations"]) < 1.0e-7
                assert q["iterations"][-1]["rate_mismatch"] < 0.001
                assert q["iterations"][-1]["relative_dissipation_mismatch"] < 0.005
                assert q["shifted"]["relative_dissipation_mismatch"] < 0.005
            elif key == "native":
                assert (
                    max(trial["replay"]["maximum_absolute_changes"].values()) < 1.0e-9
                )
            budget = read("budget-" + suffix)
            count += len(budget)
            assert (
                len(budget) == 56
                and max(max(v["errors"].values()) for v in budget.values()) < 1.0e-7
            )
    assert count == 1120
    print(count, "harmonic balances verified")


if __name__ == "__main__":
    assert __debug__
    locks()
    geometry()
    dynamics()
    score()
