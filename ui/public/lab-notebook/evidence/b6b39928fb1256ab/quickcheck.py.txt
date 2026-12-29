"""Recompute headline measures from frozen summaries, without field archives."""

import json
import math
from hashlib import sha256
from pathlib import Path
from statistics import mean


def read(label):
    return json.loads(Path(label + ".json").read_text())


def verify():
    names = [
        "cutoff",
        "early",
        "prejoin",
        "prejson",
        "issued",
        "drivers",
        "residual",
        "analog",
        "sky",
        "constituents",
        "advection",
        "distortion",
        "river",
        "hybrid",
    ]
    checks = 0
    for key in names:
        for line in Path(key + ".sha256").read_text().splitlines():
            expected, name = line.split("  ")
            assert Path(name).name == name
            value = Path(name).read_bytes().replace(b"\r\n", b"\n")
            assert sha256(value).hexdigest() == expected, name
            checks += 1
    c = read("cutoff")["cases"]
    assert len(c) == 9
    tested = {k for k, v in c.items() if v["geometry"]}
    assert len(tested) == 7
    print(checks, "plan and source checks passed")
    print(
        "Counts in training and verification, current then difference. Depth in metres."
    )
    for k in sorted(c):
        v = c[k]
        if k not in tested:
            print(k, "no geometry")
            continue
        a, b = v["training"], v["target"]
        assert a["last"] < v["issue"] == b["start"]
        counts = [q["support"][f]["n"] for f in ["flow", "jump"] for q in (a, b)]
        print(k, *counts, round(v["geometry"]["depth"], 3))
    rows = {}
    for key in [
        "baseline",
        "residual",
        "analog",
        "sky",
        "constituents",
        "advection",
        "distortion",
        "river",
        "hybrid",
    ]:
        rows[key] = read(key)["cases"]
        hashes = read(key + "-predictions")
        assert set(rows[key]) == tested == set(hashes)
        for site, v in rows[key].items():
            assert hashes[site]["train"] == c[site]["training"]["content"]
            assert len(bytes.fromhex(hashes[site]["prediction"])) == 32
            for f, g in [("velocity", "flow"), ("salt", "jump")]:
                for part in ["training", "target"]:
                    q = c[site][part]["support"][g]
                    assert q["n"] == sum(q["daily"])
                support = c[site]["target"]["support"][g]
                assert v["adequate"][f] == (
                    min(c[site][p]["support"][g]["n"] for p in ["training", "target"])
                    >= 0.8 * 1344
                )
                for tag, r in v[f].items():
                    if tag in rows["baseline"][site][f]:
                        assert r == rows["baseline"][site][f][tag]
                    assert r["n"] == support["n"]
                    ss = sum(
                        n * e * e for n, e in zip(support["daily"], r["daily"]) if n
                    )
                    assert math.isclose(ss / r["n"], r["rms"] ** 2, rel_tol=1e-10)
                    if f == "velocity":
                        assert math.isclose(
                            r["rms"] ** 2,
                            r["mean_rms"] ** 2 + r["shear_rms"] ** 2,
                            rel_tol=1e-10,
                        )
                        assert 0 <= r["hits"] <= r["opposed"]
                        for dr in ("flood", "ebb"):
                            a = r[dr]
                            assert (
                                a["common"]
                                <= a["individually_matched"]
                                <= min(a["observed"], a["predicted"])
                            )
            for method in ["column", "steady"]:
                audit = hashes[site]["log"][method]
                assert audit["mean_speed"] < 1.0e-10 and audit["mean_salt"] < 1.0e-8
    return rows


def table(rows, f, sites):
    scale = 100 if f == "velocity" else 1
    print("\n", f, "cm/s" if scale == 100 else "uS/cm", *sites)
    print(
        "source method | mean issue RMS, first five, second week, wins vs seven | RMS per issue"
    )
    seen = {}
    for tag, results in rows.items():
        for name in results[sites[0]][f]:
            v = [results[s][f][name] for s in sites]
            if name in seen and seen[name] == v:
                continue
            if name in seen:
                name = tag + "_" + name
            seen[name] = v

            def avg(m, v=v):
                return round(mean(x[m] for x in v) * scale, 3)

            wins = sum(
                r["rms"] < rows["baseline"][s][f]["lunar"]["rms"]
                for s, r in zip(sites, v)
            )
            print(
                tag,
                name,
                "|",
                avg("rms"),
                avg("first5"),
                avg("week2"),
                wins,
                "|",
                *[round(x["rms"] * scale, 3) for x in v],
            )
    if scale != 100:
        return
    print(
        "method | correctly signed opposed, measured opposed, false | to flood then ebb: observed predicted matched common MAE seven_on_common"
    )
    for name, v in seen.items():

        def events(dr, v=v):
            q = [r[dr] for r in v]
            total = sum(r["common"] for r in q)
            out = [
                sum(r[n] for r in q)
                for n in ("observed", "predicted", "individually_matched", "common")
            ]
            if total:
                out.extend(
                    round(sum(r.get(n, 0) * r["common"] for r in q) / total, 2)
                    for n in ["mae", "lunar"]
                )
            return out

        print(
            name,
            "|",
            *[sum(r[n] for r in v) for n in ("hits", "opposed", "false")],
            "|",
            *events("flood"),
            "|",
            *events("ebb"),
        )


if __name__ == "__main__":
    rows = verify()
    for f in ("velocity", "salt"):
        cases = sorted(k for k, x in rows["baseline"].items() if x["adequate"][f])
        table(rows, f, cases)
        if f == "salt":
            table(rows, f, [k for k in cases if k.endswith("CM24")])
    print(
        "\nConditional substitution is separate. Velocity (cm/s), difference (uS/cm)."
    )
    for site, x in read("drivers")["conditional"].items():
        for f, scale in [("velocity", 100), ("salt", 1)]:
            count = {r["n"] for r in x[f].values()}
            if not count:
                continue
            assert len(count) == 1
            print(
                site,
                f,
                count.pop(),
                *[
                    name + "=" + str(round(scale * r["rms"], 2))
                    for name, r in x[f].items()
                ],
            )
