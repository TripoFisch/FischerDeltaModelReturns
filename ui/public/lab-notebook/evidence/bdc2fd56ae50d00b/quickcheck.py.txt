"""Check study files without requiring raw observations. Run in this directory."""

import hashlib
import json
import statistics
from pathlib import Path


def get(k):
    return json.loads(Path(k + ".json").read_text())


def mean(x):
    return statistics.mean(x)


def fmt(x):
    return f"{x:.7g}"


def main():
    hashes = 0
    for file in (
        "request",
        "meta",
        "bearing",
        "gradient",
        "compare",
        "alternatives",
        "strain",
        "overturn",
    ):
        for line in Path(file + ".sha256").read_text().splitlines():
            digest, name = line.split()
            assert (
                hashlib.sha256(
                    Path(name).read_bytes().replace(b"\r\n", b"\n")
                ).hexdigest()
                == digest
            ), name
            hashes += 1
    print("Validated preregistration and computational seals", hashes)
    head = get("bearing")
    water = get("water")
    assert len(water) == 18
    print("USGS 00095 retrieved rows", sum(r["count"] for r in water.values()))
    for s, expected in [("CM24", 278), ("CM31", 234), ("TOL", 224)]:
        for m, r in head[s].items():
            if "full" not in r:
                continue
            for v in [r["full"], *r["depth"], *r["fortnights"]]:
                if v:
                    assert v["pass_axis"] and abs(v["heading"] - expected) < 0.01
            print(
                m,
                s,
                "profiles",
                r["n"],
                "PCA",
                fmt(r["full"]["pca"]),
                "downstream",
                expected,
            )
    local = get("gradient")
    for m, r in local.items():
        for k, p in r["contrasts"].items():
            a = p["trailing"]
            assert a["positive_robust"] == a["robust_n"]
            print(
                m,
                k,
                "positive trailing robust",
                a["positive_robust"],
                "mean uS/cm",
                fmt(a["mean"]),
            )
    scored = [
        r["fortnights"][1]
        for v in local.values()
        for r in v["endpoint"].values()
        if r["strong"]
    ]
    assert len(scored) == 5
    c = get("compare")
    alt = get("alternatives")
    assert set(alt) == set(c["cases"])
    for k in ("adjacent", "plane", "buoyancy", "path", "work"):
        source = alt if k in ("path", "work") else c["cases"]
        for v in source.values():
            if k in v:
                assert v[k]["strong"] == all(a["n"] >= 1076 for a in v[k]["halves"])
    groups = {"local": scored}
    for k in ("adjacent", "plane", "buoyancy", "path", "work"):
        source = alt if k in ("path", "work") else c["cases"]
        groups[k] = [
            v[k]["halves"][1] for v in source.values() if k in v and v[k]["strong"]
        ]
    strain = get("strain")
    groups["strain"] = [r["halves"][1] for r in strain.values() if r["strong"]]
    for part in ("flood", "slack", "ebb"):
        z = [r["strain"][1][part] for r in strain.values() if r["strong"]]
        n = sum(r["n"] for r in z)
        print(
            part,
            "n",
            n,
            "same sign",
            sum(r["same_sign"] for r in z),
            "mean abs observed",
            fmt(sum(r["n"] * r["measured_abs"] for r in z) / n),
            "strain estimate",
            fmt(sum(r["n"] * r["strain_abs"] for r in z) / n),
        )
    groups["overturn"] = [
        r["halves"][1] for r in get("overturn").values() if r["strong"]
    ]
    for k, rows in groups.items():
        print(
            "\n",
            k,
            "eligible records",
            len(rows),
            "paired quarter hours",
            sum(v["n"] for v in rows),
        )
        base = {
            "local": "nominal30",
            "buoyancy": "projected",
            "work": "neutral",
            "strain": "neutral",
            "overturn": "neutral",
        }.get(k, "regional")
        for name in rows[0]["rms"]:
            rmse = mean(r["rms"][name] for r in rows)
            wins = sum(r["rms"][name] < r["rms"][base] for r in rows)
            print(name, fmt(rmse), "m/s, wins", wins, "vs", base, end=" ")
            if "timing" in rows[0]:
                for turn in ("flood", "ebb"):
                    subset = [r["timing"][turn] for r in rows]
                    n = sum(a["common"] for a in subset)
                    mae = sum(a["mae"][name] * a["common"] for a in subset) / n
                    hit = sum(a["matched"][name] for a in subset)
                    all_events = sum(a["observed"] for a in subset)
                    extra = sum(a["predicted"][name] for a in subset) - hit
                    assert hit <= all_events and extra >= 0
                    print(
                        turn,
                        fmt(mae),
                        "min common",
                        n,
                        "matched",
                        hit,
                        "of",
                        all_events,
                        "extra",
                        extra,
                        end=" ",
                    )
                print(
                    "opposed",
                    sum(a["opposite"][name] for a in rows),
                    "observed",
                    sum(a["opposite"]["observed"] for a in rows),
                    end=" ",
                )
            if k == "overturn":
                print(
                    "correct, false, missed",
                    *[
                        sum(a[key][name] for a in rows)
                        for key in ("correct", "false", "missed")
                    ],
                    end=" ",
                )
            print()


if __name__ == "__main__":
    import io
    from contextlib import redirect_stdout

    report = io.StringIO()
    with redirect_stdout(report):
        main()
    print("\n".join(row.rstrip() for row in report.getvalue().splitlines()))
