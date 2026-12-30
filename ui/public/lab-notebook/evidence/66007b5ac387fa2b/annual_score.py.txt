"""Verify every 2024 control against the previously committed yearly evidence."""

from point_stats import OLD, load

assert OLD.name == "heat216_tidal_20261230"


from audit_yearpulse import same
from audit_yearsignal import components


def check(folder, study):
    raw, stats = same(folder, study)
    base = load(OLD / "yearpulse.json")
    score = components(raw)
    notes = raw["evidence"]
    assert (
        len(notes["memory"]) == 136
        and min(notes["memory"]) >= 0
        and max(notes["memory"]) <= 1
    )
    assert all(0 <= i <= 136 for i in notes["adjustments"].values())
    for g, rows in raw["records"].items():
        for band, z in rows.items():
            for k in ("rmse", "hourly", "mae", "bias"):
                assert abs(z[k][4] - base["records"][g][band][k][-1]) < 1e-9
        cross = notes["checks"][g]
        earlier = stats[g]
        earlier["changes"] = cross["changes"]
        earlier["n_changes"] = cross["n"]
        slices = cross["offsets"]
        assert sum(r["n"] for r in slices.values()) == rows["all"]["n"]
        assert sum(r["hours"] for r in slices.values()) == rows["all"]["hours"]
        assert slices["0"] == rows["spaced"]
        controls = (
            ("hold", "direct", "entry")
            if study == "changestorage"
            else ("hold", "direct")
        )
        for j, k in enumerate(raw["methods"][5:], 5):
            test = earlier["methods"][k]
            test["checks"]["changes"] = cross["changes"][k] < min(
                cross["changes"][m] for m in controls
            )
            test["checks"]["reference"] = all(
                score[g][b][q][k] < min(score[g][b][q][m] for m in controls)
                for b in ("all", "week2", "day14")
                for q in ("rmse", "hourly", "mae")
            )
            if study == "changestorage":
                test["checks"]["entry_omissions"] = all(
                    v["rmse"][k] < v["rmse"]["entry"]
                    for b, v in score[g].items()
                    if b.startswith("except_")
                )
            test["checks"]["short"] = all(
                score[g][b]["rmse"][k] < score[g][b]["rmse"]["short"]
                for b in ("all", "week2", "day14")
            )
            test["offsets"] = sum(
                r["rmse"][j] < min(r["rmse"][raw["methods"].index(m)] for m in controls)
                for r in slices.values()
            )
            test["checks"]["offsets"] = test["offsets"] >= 8
            test["passes"] = all(test["checks"].values())
        del earlier["methods"]["entry"]
    return stats
