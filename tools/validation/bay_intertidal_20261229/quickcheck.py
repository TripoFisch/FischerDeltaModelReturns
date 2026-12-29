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


def shoreline():
    assignment = read("paths")
    geometry = read("domain")
    assert geometry["prior"] == digest("paths.sha256") == assignment["identity"]
    assert geometry["paths"] == digest("paths.json")
    assert (
        geometry["contact"]["ocean_leak"] == 0
        and geometry["contact"]["gate_segments"] == 1
    )
    vals = assignment["cases"]
    assert vals["parts"]["levels"] == vals["fine"]["levels"]
    for grid, row in vals.items():
        assert (
            row["attached_m2"] + row["unattached_m2"]
            == assignment["eligible_finite_m2"]
        )
        assert row["attached_m2"] >= max(
            k["reached_m2"] for k in row["levels"].values()
        )
        for year in ("2020", "2022"):
            report = read(f"area-{year}-{grid}")
            assert report["prior"] == row["area_m2"] and report["allow_delay"]
            assert report["lock"] == digest("capacity.sha256")
            stats = report["stats"]
            assert (
                abs(stats["total_m2"] / report["alternate"]["total_m2"] - 1.0) < 0.0051
            )
            for state in (stats, report["alternate"]):
                assert state["original_pixels"] * 3600 == row["area_m2"]
                assert 0 < state["active_m2"] <= row["area_m2"]
                assert 0 < state["extra_m2"] <= row["attached_m2"]
                assert (
                    state["worst_relative_direct"] < 1.0e-8
                    and not state["unavailable_indices"]
                )
                np.testing.assert_allclose(
                    state["total_m2"], state["active_m2"] + state["extra_m2"]
                )
            print(
                grid,
                year,
                "alternate sampling change (%)",
                round(report["difference"] * 100, 5),
            )
    maximum = []
    n = 0
    for f in sorted(Path().glob("trial-*.json")):
        trial = read(f.stem)
        assert trial["lock"] == digest("waves.sha256") and trial["admissible"]
        assert digest(trial["file"]) == trial["sha256"]
        transfer = np.load(trial["file"], allow_pickle=False)
        assert transfer["supported"].all()
        if "control" in trial:
            assert max(trial["control"].values()) < 1.0e-9
        data = read(f.stem.replace("trial-", "balance-"))
        assert len(data) == 56 and set(transfer["names"]) == set(data)
        for k, m in trial["residuals"].items():
            assert m == max(x["errors"][k] for x in data.values()) and m < 1.0e-7
            maximum.append(m)
        for wave in data.values():
            p = wave["power_W"]
            assert (
                min(p[k] for k in ("mouth", "east", "lag", "dissipated", "crossings"))
                >= 0
            )
            np.testing.assert_allclose(
                p["mouth"],
                sum(p[k] for k in ("east", "lag", "dissipated", "crossings")),
                rtol=1.0e-7,
            )
            assert wave["net_transfer_m3_s"] < 1.0e-7
            n += 1
    assert n == 24 * 56
    print(n, "wave budgets, largest relative discrepancy", max(maximum))
    decision = read("grade")
    assert decision["identity"] == digest("score.sha256")
    for grid in ("", "300"):
        ref = "compound" + grid
        for alt in ("drain", "wet", "delay", "direct", "joint"):
            name = alt + grid
            levels = [yr[name][ref]["passes"] for yr in decision["water"].values()]
            table = [
                record[name][ref]
                for yr in decision["currents"].values()
                for record in yr.values()
            ]
            wins = [x["passes"] for x in table if x["eligible"]]
            assert len(wins) == 10 and len(levels) == 3
            print(
                name,
                "passes vs",
                ref,
                "water years",
                sum(levels),
                "current records",
                sum(wins),
            )


if __name__ == "__main__":
    assert __debug__
    locks()
    shoreline()
    score()
