"""Numerical and coverage audit using published records only."""

import json
from hashlib import sha256
from pathlib import Path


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


def check():
    volume = get("volume")["scenarios"]
    fields = get("currents")["records"]
    traces = get("traces")["cases"]
    travel = get("travel")["grids"]
    total = 0
    eligible = 0
    refusals = 0
    for case in ("trial", "original", "sleeve", "full"):
        v = volume[case]
        count = v["intervals"]
        assert fields[case]["n_frames"] == count + 1 and v["unsupported"] == 0
        c = traces[case]
        assert c["turn_count"] == sum(x["count"] for x in c["turns"].values())
        assert c["macro_identity_error"] < 1.0e-8
        for name, k in (("old", 25), ("restored", 6)):
            row = v["blend"][name]
            for mode in row["methods"].values():
                assert mode["checks"] == 3 * k * count
            assert row["methods"]["face"]["release"] == 0
            assert row["methods"]["velocity"]["release"] > 0
            assert (
                abs(
                    sum(row["velocity_bend"]["by_contact_net_m3"])
                    - row["velocity_bend"]["signed_m3"]
                )
                < 1.0e-5
            )
            assert (
                abs(
                    sum(row["velocity_bend"]["by_contact_absolute_m3"])
                    - row["velocity_bend"]["absolute_m3"]
                )
                < 1.0e-5
            )
        m = c["methods"]["macro"]
        assert not any(m[k] for k in ("release", "strict", "axis_wrong", "sign"))
        assert (
            max(
                m[k]
                for k in (
                    "max_edge_m3s",
                    "max_jump_ms",
                    "divergence_bound_ms",
                    "max_off_axis_ms",
                )
            )
            < 1.0e-8
        )
        walk = travel[case]["cases"]
        assert len(walk) == 12
        for mode in walk.values():
            assert mode["rows"] == 6 * (count + 1)
            assert (
                mode["supported"] == mode["resident"] + mode["side"] + mode["returns"]
            )
            for key in (
                "rows",
                "supported",
                "returns",
                "before_slack",
                "early_bad",
                "departure_mismatch",
            ):
                assert sum(q[key] for q in mode["contacts"].values()) == mode[key]
            assert mode["largest_error_m"] < 0.001 and not mode["departure_mismatch"]
        w = walk["macro_certificate"]
        assert w["passes"] and not w["early_bad"] and not w["before_slack"]
        total += w["rows"]
        eligible += w["supported"]
        refusals += w["returns"]
        print(
            case,
            count,
            "intervals",
            w["supported"],
            "tested",
            w["returns"],
            "post-reversal returns",
        )
    assert traces["full"]["methods"]["transport"]["axis_wrong"] > 0
    assert travel["original"]["cases"]["macro_reference"]["early_bad"] == 1
    print(
        total,
        "nominal positions",
        eligible,
        "with neighbouring frame",
        refusals,
        "returns after reversal",
    )


if __name__ == "__main__":
    check()
