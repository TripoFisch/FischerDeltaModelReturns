"""Numerical and coverage audit using published records only."""

import json
from hashlib import sha256
from pathlib import Path
from statistics import median


def get(k):
    path = Path(k + ".sha256")

    def digest(f):
        return sha256(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest()

    for row in path.read_text().splitlines():
        h, n = row.split("  ", 1)
        assert Path(n).name == n and digest(Path(n)) == h
    data = json.loads(Path(k + ".json").read_bytes())
    assert data["identity"] == digest(path)
    return data


def validate_velocity(row):
    for k, sub in row["assessment"].items():
        checks = []
        for region, s in row["stats"][k].items():
            for f in ("rms_ms", "area_rms_ms", "max_ms", "p99_ms"):
                ref = min(row["stats"][j][region][f] for j in ("velocity", "transport"))
                checks.append(s[f] < ref if "rms" in f else s[f] <= ref + 0.001)
        assert all(checks) == sub["all_velocity"]


def timing(p):
    short = p["shallow"]
    assert len(set(short["dry"].values())) == 1
    for kind, v in short["details"].items():
        assert len(v) == short["rows"]
        for x in v:
            assert x["it"] <= 60
        for t in short["performance"][kind]:
            assert sum(t["counts"].values()) == len(v)
            if "matrix_nnz" in v[0]:
                assert all(
                    x["matrix_nnz"] > 0
                    and ("fallback" in x or x["trial_residual"] <= 1.0e-7)
                    for x in v
                )
                assert t["counts"].get("dry_or_shallow") == len(v)
            else:
                assert t["counts"].get("shallow", 0) == sum(
                    "fallback" not in x for x in v
                )
    methods = [
        j for j in short["metrics"] if j != "direct" and short["metrics"][j]["passes"]
    ]
    chosen = min(methods, key=short["median"].get) if methods else None
    assert chosen == short["best"]
    for k in ("shallow", "original", "sleeve", "full"):
        if k not in p:
            continue
        row = p[k]
        r = len(row["order"])
        assert r == (3 if k in ("shallow", "original") else 1)
        for method, s in row["performance"].items():
            assert (
                len(s) == r and median(x["seconds"] for x in s) == row["median"][method]
            )
            x = row["metrics"][method]
            assert all(x[t]["checks"] == row["rows"] * 31 for t in ("native", "wide"))
            acceptable = (
                x["peak"] <= 1.0e-6
                and not any(x["extra_strict"].values())
                and not x["native"]["release"]
                and not x["wide"]["release"]
                and all(g.get("residual", 0.0) <= 1.0e-7 for g in s)
            )
            assert x["passes"] == acceptable
        if k != "shallow":
            t = row["median"]
            count = sum(
                a["seconds"] < b["seconds"]
                for a, b in zip(
                    row["performance"][chosen], row["performance"]["wet"], strict=True
                )
            )
            assert count == row["wins"]
            fast = t[chosen] < min(t["wet"], t["direct"]) and (
                k != "original" or (t[chosen] <= 0.95 * t["wet"] and count >= 2)
            )
            assert row["pass"] == (
                fast
                and row["metrics"][chosen]["passes"]
                and row["metrics"]["wet"]["passes"]
            )
        print(k, row["rows"], "crossings", row["median"])
    assert ("original" in p) == bool(chosen)
    for tag in ("sleeve", "full"):
        assert (tag in p) == bool(p.get("original", {}).get("pass"))


def check():
    alias = get("alias")["cases"]
    hourly = get("hourly")["cases"]
    budgets = get("budgets")["cases"]
    for k in ("original", "sleeve", "full"):
        table = alias[k]["spacings"]
        for slot, measure in table.items():
            for law, series in measure["approaches"].items():
                assert (
                    series["restored"]
                    == alias["original"]["spacings"][slot]["approaches"][law][
                        "restored"
                    ]
                )
        for x in table.values():
            assert x["hidden"] + x["snapshots"] == 497
            for series in x["approaches"].values():
                for sub, n in (("old", 25), ("restored", 6)):
                    t = series[sub]
                    assert t["checks"] == x["hidden"] * n
                    assert t["release"] > 0
                    assert abs(sum(t["by_contact_net"]) - t["signed_m3"]) < 1.0e-5
                    assert abs(t["checks"] * t["rmse_m3s"] ** 2 - t["rss"]) < 1.0e-4
                    assert (
                        t["phase"]["matched"] + t["phase"]["missing"]
                        == t["phase"]["target"]
                    )
        assert table["4"]["approaches"]["linear"]["restored"]["sign"] == 30
        assert table["4"]["approaches"]["cubic"]["restored"]["phase"]["extra"] == 2
        h = hourly[k]
        assert h["positions"] == list(range(97, 594, 4))
        assert h["existing"] + h["missing_stored"] == len(h["native"]) == 125
        assert not h["discrepancy"]["release"]
        g = budgets[k]
        assert (
            not g["domain"]["missing_join_edges"] and not g["domain"]["missing_owners"]
        )
        assert g["domain"]["depth_bound_min_m"] >= 0.1
        for method, obj in g["models"].items():
            for step, y in obj["spacings"].items():
                assert y["contact"]["checks"] == table[step]["hidden"] * 31
                assert y["meets_flux"] == (method != "opening")
                assert y["max_shared_tangent_ms"] > 0.01
                if method != "opening":
                    assert (
                        max(y["bounds_m3s"].values()) <= 1.0e-6
                        and not y["contact"]["release"]
                    )
        print(
            k,
            g["domain"]["retained"],
            "connected triangles",
            g["domain"]["join_edges"],
            "channel edges",
        )
    assert hourly["full"]["missing_stored"] == 93
    assert len(hourly["original"]["repeat"]) == 5
    assert max(x["max_ms"] for x in hourly["original"]["repeat"]) <= 1.0e-6
    withheld = get("withheld")["records"]
    raw = get("stream")["records"]
    tested = get("resistance")
    assert (
        len(tested["synthetic"]) == 6
        and max(o["difference"] for o in tested["synthetic"]) < 1.0e-7
    )
    for step, n in (("4", 372), ("16", 465)):
        t = withheld[step]
        validate_velocity(t)
        assert t["n"] == n and t["stats"]["velocity"]["domain"]["n"] == n * 9806
        assert not t["assessment"]["tide_geometry"]["all_velocity"]
        v = raw[step]
        validate_velocity(v["paired"])
        assert not any(
            x["numerical"] for p in v["metrics"].values() for x in p["results"].values()
        )
        for law, test in tested["cases"].items():
            y = test[step]
            validate_velocity(y["performance"])
            assert not any(y["screen"].values()) and len(y["screen"]) == 10
            for result in y["bounds"].values():
                for value in result.values():
                    b = value["bounds"]
                    assert (
                        value["valid"]
                        and max(b["flux"], b["divergence"]) < 1.0e-6
                        and max(2 * b["shared_trace"], b["bank"], b["spoke"]) < 1.0e-7
                    )
        print(
            step, "quarter hours", n, "hidden", len(tested["cases"]), "conductance laws"
        )
    timing(get("shoals"))
    timing(get("ordering"))
    for k in ("variational", "viscosity"):
        variational = get(k)
        assert len(variational["laws"]) == 3
        for label, answer in variational["laws"].items():
            assert len(answer["ratio"]) == 31
            adm = (
                answer["residual"] <= 1.0e-7
                and max(answer["ratio"]) <= 1.0000001
                and answer["positive"]
            )
            for step in ("4", "16"):
                trial = answer[step]
                method = trial["methods"]
                validate_velocity(method)
                for key, source in (
                    ("minimum", "primary"),
                    ("tide_minimum", "with_tide"),
                ):
                    precise = trial["cert"][source]["holds"]
                    assert trial["decision"][key] == (
                        precise
                        and adm
                        and method["assessment"][key]["all_velocity"]
                        and not method["tide_contact"]["minimum"]["release"]
                    )
            print(
                label,
                answer["freedoms"],
                "degrees of freedom",
                answer["residual"],
                "residual",
            )
    attr = get("attribution")
    assert len(attr["ports"]) == 31
    for q in attr["witness"].values():
        assert len(q["rates"]) == 31 and len(q["times"]) == 3
        for column in ("motion", "interpolation", "sum"):
            vector = q[column]["xy"]
            for i in (0, 1):
                assert (
                    abs(vector[i] - sum(r[column]["xy"][i] for r in q["rates"]))
                    < 1.0e-9
                )
            assert abs(q[column]["length"] ** 2 - sum(z * z for z in vector)) < 1.0e-9
        assert (
            q["dominant"]
            == max(q["rates"], key=lambda item: item["sum"]["length"])["contact"]
        )
        assert (
            q["nearest"]
            == min(q["rates"], key=lambda item: item["distance_m"])["contact"]
        )
        assert q["valid"] == (
            q["error_ms"] <= 1.0e-5
            and all(max(t["antisymmetry"], t["rebuild"]) <= 1.0e-6 for t in q["times"])
        )
        print(q["row"], q["triangle"], q["error_ms"], "peak reproduction", q["valid"])
    records = {
        "fixed": get("pressuretime"),
        **get("slip")["laws"],
        **{"shore_" + k: r for k, r in get("shoretransfer")["laws"].items()},
    }
    for name, record in records.items():
        accepted = {"linear", "spline", "local", "tidal"}
        for step, case in record["cases"].items():
            validate_velocity(case)
            if name.startswith("shore_"):
                assert step == "16" and case["hidden"] == 93
            else:
                assert case["replay"] <= 1.0e-6
            for key, diagnostic in case["time"].items():
                assert diagnostic["budget"]["checks"] == 31 * (
                    93 if name.startswith("shore_") else 372 if step == "4" else 465
                )
                assert diagnostic["raw"]["release"] > 0
                assert diagnostic["eligible"] == (
                    diagnostic["passes"]
                    and case["assessment"][key]["all_velocity"]
                    and record["solve"]["residual"] <= 1.0e-7
                    and max(record["solve"]["ratio"]) <= 1.0000001
                    and record["solve"]["positive"]
                )
                if (
                    not diagnostic["eligible"]
                    or diagnostic["signal"] * record["solve"].get("bank_normal", 0.0)
                    >= 1.0e-7
                ):
                    accepted.discard(key)
        assert sorted(accepted) == sorted(record["both"])
        print(name, record["both"], "on the available clock checks")


if __name__ == "__main__":
    check()
