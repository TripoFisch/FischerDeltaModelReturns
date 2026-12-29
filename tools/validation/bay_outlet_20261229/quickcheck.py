"""Audit frozen payloads and re-score every paired signed-difference file offline."""

import hashlib
import json
from pathlib import Path

import numpy as np


def read(p):
    return json.loads(Path(p).read_bytes())


def digest(path):
    assert path.name == str(path) and path.is_file()
    body = path.read_bytes()
    if path.suffix in (".sha256", ".md", ".py", ".json"):
        body = body.replace(b"\r\n", b"\n")
    return hashlib.sha256(body).hexdigest()


def matched(signed, methods, expected):
    for i, k in enumerate(methods):
        data = signed[:, i]
        baseline = signed[:, 0]
        d = abs(data) - abs(baseline)
        given = expected[k]
        assert data.size == given["n"]
        assert given["wins"] == int((d < 0).sum())
        assert given["losses"] == int((d > 0).sum())
        assert given["ties"] == int((d == 0).sum())
        np.testing.assert_allclose(
            [data.mean(), np.mean(abs(data)), np.sqrt(np.mean(data * data))],
            [given[x] for x in ("bias", "mae", "rms")],
            rtol=2.0e-12,
            atol=1.0e-9,
        )


def verify_sensitivity():
    s = read("sensitivity.json")
    assert s["provisional"]["approval"] == "Provisional"
    path = Path("four-errors.npz")
    assert digest(path) == s["error_sha256"]
    pairs = 0
    with np.load(path, allow_pickle=False) as f:
        for quality, clocks in s["results"].items():
            for zone, alterations in clocks.items():
                for test, record in alterations.items():
                    errors = f[f"{quality}_{zone}_{test}"]
                    dates = np.array(record["dates"], dtype="datetime64[D]").astype(int)
                    assert errors.shape == (
                        len(dates),
                        len(s["signed_difference_keys"]),
                    )
                    for j in (1, 7, 14):
                        starts = [
                            i
                            for i in range(len(dates) - j + 1)
                            if dates[i + j - 1] - dates[i] == j - 1
                        ]
                        thin = []
                        for i in starts:
                            if not thin or i >= thin[-1] + j:
                                thin.append(i)
                        for name, ids in (("all", starts), ("disjoint", thin)):
                            rows = record["windows"][str(j)][name]
                            assert len(ids) == rows["n"]
                            if not ids:
                                continue
                            e = np.stack([errors[k : k + j].mean(axis=0) for k in ids])
                            for i, quantity in enumerate(s["signed_difference_keys"]):
                                expected = rows["panels"]["all"]["estimates"][quantity]
                                data = e[:, i]
                                np.testing.assert_allclose(
                                    [
                                        data.mean(),
                                        np.mean(abs(data)),
                                        np.sqrt(np.mean(data * data)),
                                    ],
                                    [
                                        expected[x]
                                        for x in ("bias_m3s", "mae_m3s", "rmse_m3s")
                                    ],
                                    rtol=2.0e-12,
                                    atol=1.0e-9,
                                )
                            pairs += 1
    print("Four-channel provisional summaries checked", pairs)


def review(name, daily):
    item = read(name + ".json")
    tags = item["methods"]
    path = Path(name + "-errors.npz")
    assert digest(path) == item["error_sha256"]
    with np.load(path, allow_pickle=False) as f:
        if daily:
            launches = f["launch_ordinal"]
            cut = f["limits_ordinal"]
            assert np.all(np.diff(launches) > 0)
            for i, delay in enumerate(item["delays"]):
                assert np.array_equal(cut[i, :, 0], launches - 1 - delay)
                assert np.all(cut[i, :, 1] < cut[i, :, 0] - 13)
                if name == "drainage":
                    assert np.all(f[f"last_match_ordinal_{delay}"] <= cut[i, :, 0:1])
                    w = f[f"weights_{delay}"]
                    assert np.min(w) >= 0 and np.max(w) <= 1.0
                for target, values in item["targets"].items():
                    errors = f[target][i]
                    good = np.isfinite(errors).all(axis=(1, 2))
                    assert np.array_equal(good, np.isfinite(errors[:, 0]).all(axis=1))
                    scores = values[str(delay)]["all"]
                    assert scores["issues"] == int(good.sum()) and good.sum() > 0
                    matched(errors[good], tags, scores["all"])
                    matched(errors[good].mean(axis=2), tags, scores["mean_14d"])
                    for j in range(14):
                        matched(errors[good, :, j], tags, scores["leads"][str(j + 1)])
            print(
                name,
                "issued-label simulations",
                len(launches),
                "accepted for study",
                [k for k, v in item["passes"].items() if v["passed"]],
            )
        else:
            assert item["delays_h"] == [0, 3, 12]
            for h in item["delays_h"]:
                table = item["scores"][str(h)]
                dates = f[f"dates_{h}"]
                assert np.all(np.diff(dates) > 0)
                if name == "short":
                    assert np.max(abs(f[f"known_fraction_{h}"][:, 2:])) == 0.0
                for target in ("proxy", "Dayflow"):
                    errors = f[f"errors_{target}_{h}"]
                    assert len(dates) == len(errors) == table["paired"]
                    full = np.isfinite(errors).all(axis=(1, 2))
                    matched(errors[full], tags, table[target]["complete"]["all"])
                    matched(errors[full, :, 2:], tags, table[target]["d3_14_complete"])
                    for j in range(14):
                        good = np.isfinite(errors[:, :, j]).all(axis=1)
                        scores = table[target]["all_available_by_lead"][str(j + 1)]
                        matched(errors[good, :, j], tags, scores)
            print(
                name,
                "aligned first days",
                item["scores"]["3"]["paired"],
                "accepted for study",
                [k for k, v in item["decisions"].items() if v["passed"]],
            )


def weekly():
    report = read("week.json")
    path = Path("week-errors.npz")
    assert digest(path) == report["error_sha256"]
    assert report["runner"]["maximum_disagreement_m3s"] < 1.0e-9
    n = 0
    with (
        np.load(path, allow_pickle=False) as f,
        np.load("drainage-errors.npz", allow_pickle=False) as before,
    ):
        assert np.array_equal(f["launch_ordinal"], before["launch_ordinal"])
        for k, d in report["scores"].items():
            for i, h in enumerate(report["delays"]):
                rows = f[k][i]
                valid = np.isfinite(before[k][i]).all(axis=(1, 2))
                assert np.array_equal(valid, np.isfinite(rows).all(axis=(1, 2)))
                assert np.array_equal(
                    rows[valid, 1:], before[k][i, valid][:, [0, -1], 2:]
                )
                data = rows[valid]
                table = d[str(h)]["all"]
                matched(data, report["methods"], table["all"])
                for j in range(12):
                    matched(
                        data[:, :, j], report["methods"], table["leads"][str(j + 3)]
                    )
                n += 1
    print("Paired weekly fallback comparisons", n)


if __name__ == "__main__":
    assert __debug__
    locks = sorted(Path().glob("*.sha256"))
    for p in locks:
        for line in p.read_text().splitlines():
            h, name = line.split("  ", 1)
            assert digest(Path(name)) == h, name
    print(len(locks), "frozen input lists verified")
    obs = read("comparison.json")
    assert obs["panels"]["all"]["all"]["checks"]["all"]["aligned"]["n"] == 1004
    assert not obs["passes"]
    assert read("station-audit.json")["supported"] is False
    assert read("station-audit.json")["sites"]["11313433"]["retained"] == [0, 0]
    verify_sensitivity()
    for name in ("outlook", "drainage", "short", "early"):
        review(name, name in ("outlook", "drainage"))
    weekly()
    print("All signed panel checks passed.")
