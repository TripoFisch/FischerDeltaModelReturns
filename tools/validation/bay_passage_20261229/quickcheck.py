"""Independent audit of the transport, timing and return probes. No network or raw inputs."""

import json
from hashlib import sha256
from pathlib import Path


def read(name):
    return json.loads(Path(name + ".json").read_bytes())


def digest(path):
    f = Path(path)
    assert f.name == path
    b = f.read_bytes()
    if f.suffix in (".py", ".md", ".json", ".sha256", ".inc", ".rs", ".txt"):
        b = b.replace(b"\r\n", b"\n")
    return sha256(b).hexdigest()


def locks():
    manifests = sorted(Path().glob("*.sha256"))
    for file in manifests:
        for line in file.read_text().splitlines():
            h, name = line.split("  ", 1)
            assert digest(name) == h, name
    print(len(manifests), "registered manifests verified")


def verify_discharge():
    metadata = read("interfaces")
    time = metadata["history"]
    assert (
        time["count"] == 603
        and time["intervals"] == [900]
        and time["excluded_rows"] == 1413
    )
    assert read("depth")["selected"] == "transport"
    assert read("pin")["eligible"] == []
    assert read("entry")["selection"] == "limited"
    for name, first, later in (
        ("original", 23, 112),
        ("full", 20, 98),
        ("sleeve", 20, 98),
    ):
        z = metadata["meshes"][name]
        assert z["baseline"] == 25 and z["unchanged"]["added"] == 6
        assert not z["without_edge"] and not z["unassigned_nonzero"]
        assert z["unchanged"]["supplement_matches"] and not z["unchanged"]["failure"]
        for route in z["routes"].values():
            assert all(
                c["stored"]["inside"] and c["stored"]["wet"] for c in route["ends"]
            )
            assert route["hydraulics"]["missing_area_or_flow"] == 0
            assert route["hydraulics"]["absolute_difference_fraction"] < 0.005
        native = read("normal")["meshes"][name]
        assert (
            sum(r["wrong_launch_sign"] for r in native["replay"]["normal"].values())
            == first
        )
        assert (
            sum(r["wrong_launch_sign"] for r in native["isolated"]["normal"].values())
            == 0
        )
        assert native["replay"]["tolerance_failures"] == 0
        assert all(
            v["passes"] for v in read("depth")["meshes"][name]["transport"].values()
        )
        assert all(
            v["passes"] for v in read("split")["meshes"][name]["solve_0.01"].values()
        )
        test = read("transfer")["meshes"][name]
        assert not test["split"]["464_0"]["passes"]
        r = test["directions"]["totals"]
        assert [r["raw"], r["corrected"], r["strong_corrected"], r["supported"]] == [
            later,
            1,
            0,
            756,
        ]
        assert test["depth"]["transport"]["exact"]["wrong_profile"] == 0
        e = read("entry")["meshes"][name]
        for k in ("mesh", "stored"):
            v = e[k]["limited"]["totals"]
            assert v["usable"] == 906 and not any(
                v[q] for q in ("wrong_corrected", "owner", "outside")
            )
        assert e["rounded"]["limited"]["totals"]["outside"] > 0
        c = read("cadence")["meshes"][name]
        assert (
            c["passes_linearity"]
            and max(c["peak_hourly_ms"], c["peak_direct_ms"]) < 1.0e-5
        )
        wrong = sum(x["wrong"] for x in c["flow"].values())
        assert c["linear"]["limited"]["totals"]["wrong_corrected"] == wrong == 30
        assert c["linear"]["flux"]["failures"] > 0
        for field in ("basis", "rounded"):
            assert c[field]["flux"]["failures"] == 0
            r = c[field]["limited"]["totals"]
            assert (
                r["usable"] == 2700
                and not r["wrong_corrected"]
                and not r["strong_wrong"]
            )
        print(
            name,
            "native launch sign errors",
            first,
            later,
            "finer phase errors",
            wrong,
            "reconstructed",
            r["wrong_corrected"],
        )


def verify_clocks():
    b = read("roundtrip")["bins"]
    assert b["closed"]["success"] == 12
    for topology in ("junction", "cut"):
        x = b[topology]
        assert x["correct_route"] == x["ok_mass"] == x["count"] == 72
        assert b[topology + "_300_steady"]["success"] == 0
    r = read("rounding")
    assert r["ok"] == r["count"] == 288 and r["strict"] == 286
    assert all(
        0 < v["difference_s"] < 1e-9 and v["back"] and v["ok"]
        for v in r["different"].values()
    )
    q = read("arrival")["summary"]
    assert all(q[k]["within_minute"] == 48 for k in ("5", "15", "30"))
    assert q["300"]["steady"]["gap_s"][0] > 439
    d = read("backdate")
    assert d["baseline_exact"] and "115 passed; 0 failed" in d["regression"]["summary"]
    v = d["summary"]
    assert len(v) == 6 and all(
        i["same_forward"] == 24 and i["flow_intact"] == 48 for i in v.values()
    )
    for row in d["cases"].values():
        assert row["preserved"] and row["ok"]
        if "patch" in row:
            assert row["patch"]["position_error_m"] < 0.001
    assert sum(x["patch"]["consistent"] for x in v.values()) == 72
    before = max(x["old"]["max_steady_error_m"] for x in v.values())
    after = max(x["patch"]["max_steady_error_m"] for x in v.values())
    print(
        "288 routed cases, 72 steady backward returns. Maximum error in metres",
        before,
        after,
    )


def verify_history():
    d = read("history")
    for dataset in ("original", "patched"):
        tests = d[dataset]["tests"]
        for k, z in tests.items():
            assert (
                z["repeat_unchanged"]
                and z["wrong_tag"] == z["wrong_phase"] == z["mass_error"] == 0
            )
            if dataset == "patched":
                assert z["zero_displaced"] == 0 and z["max_m"] < 0.001
                if k in ("same", "offset", "loop"):
                    assert z["different"] == 0
        t = tests["loop"]
        assert t["wrong_ledger"] == 0
        assert len(t["loop"]) == len(t["reference"]) == 13
        assert all(row[1:3] == [1, 41] and row[6] == 1 for row in t["loop"])
        assert t["loop"][-1][-2:] == [7, 6]
        assert t["max_m"] == max(
            abs(l[3] - r[3]) for l, r in zip(t["loop"], t["reference"], strict=True)
        )
        print(
            dataset,
            "zero-time moves",
            sum(z["zero_displaced"] for z in tests.values()),
            "largest loop error",
            t["max_m"],
        )


if __name__ == "__main__":
    locks()
    verify_discharge()
    verify_clocks()
    verify_history()
