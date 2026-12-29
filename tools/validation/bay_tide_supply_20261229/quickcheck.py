"""Audit aggregate reports and source digests without opening meter archives."""

import json
import math
from hashlib import sha256
from pathlib import Path
from statistics import mean


def read(label):
    return json.loads(Path(label + ".json").read_text())


def main():
    n = 0
    for key in [
        "first",
        "paired",
        "resolve",
        "reservoir",
        "coherence",
        "translation",
        "lag",
        "delayed",
        "port",
        "portscore",
        "envelope",
        "delay",
    ]:
        for line in Path(key + ".sha256").read_text().splitlines():
            expected, name = line.split("  ")
            assert Path(name).name == name
            value = Path(name).read_bytes().replace(b"\r\n", b"\n")
            assert sha256(value).hexdigest() == expected, name
            n += 1
    print(n, "plan, receipt and source checks passed")
    baseline = read("paired")["cases"]
    hashes = read("clocks-predictions")
    assert len(baseline) == 7
    for k, v in baseline.items():
        print(
            k,
            "strict",
            v["context"]["strict"],
            "training/target",
            *(
                f + " " + str(x["n_train"]) + "/" + str(x["n_target"])
                for f, x in v.items()
                if f != "context"
            ),
        )
    print(
        "Station-issue mean RMS. Current in cm/s, conductance in µS/cm. Wins relative to astronomical stress, hold."
    )
    print(
        "study field method count days1–14 days1–5 days8–14 day14 winsStress winsHold bias | current only: mean shear trueOpposing hits false commonF minutes commonE minutes"
    )
    for name in [
        "paired",
        "resolve",
        "reservoir",
        "coherence",
        "translation",
        "delayed",
    ]:
        cases = read(name)["cases"]
        receipts = read(("clocks" if name == "paired" else name) + "-predictions")
        assert set(cases) == set(receipts) == set(baseline)
        for k, w in cases.items():
            assert receipts[k]["train"] == hashes[k]["train"]
            assert len(bytes.fromhex(receipts[k]["predictions"])) == 32
            for f, v in w.items():
                if f == "context":
                    continue
                control = baseline[k][f]
                assert v["adequate"] == (min(v["n_train"], v["n_target"]) >= 0.8 * 1344)
                assert v["daily"] == control["daily"]
                for tag, x in v["scores"].items():
                    assert x["n"] == sum(v["daily"]) == v["n_target"]
                    ss = sum(n * e * e for n, e in zip(v["daily"], x["daily"]) if n)
                    assert math.isclose(ss / x["n"], x["rms"] ** 2, rel_tol=1.0e-9)
                    if f == "velocity":
                        assert math.isclose(
                            x["rms"] ** 2,
                            x["mean_rms"] ** 2 + x["shear_rms"] ** 2,
                            rel_tol=1.0e-9,
                        )
                        assert 0 <= x["hits"] <= x["opposed"]
                        for d in ("ebb", "flood"):
                            r = x[d]
                            assert (
                                r["common"]
                                <= r["individually_matched"]
                                <= min(r["observed"], r["predicted"])
                            )
                    else:
                        assert 0 <= x["mean25_fraction"] <= 1.000000001
        for f in ["velocity", "lower", "upper", "delta", "mid"]:
            ks = [k for k, w in cases.items() if f in w and w[f]["adequate"]]
            if not ks:
                continue
            for tag in cases[ks[0]][f]["scores"]:
                data = [cases[k][f]["scores"][tag] for k in ks]
                factor = 100 if f == "velocity" else 1
                extra = []
                if f == "velocity":
                    extra = [
                        round(100 * mean(x[r] for x in data), 3)
                        for r in ("mean_rms", "shear_rms")
                    ]
                    extra.extend(
                        sum(x[r] for x in data) for r in ("opposed", "hits", "false")
                    )
                    for d in ("flood", "ebb"):
                        total = sum(x[d]["common"] for x in data)
                        value = sum(
                            x[d]["common"] * (x[d].get("mae") or 0.0) for x in data
                        )
                        extra.extend(
                            [total, round(value / total, 2) if total else None]
                        )
                scores = []
                for r in ("rms", "first5", "week2", "daily", "bias"):
                    vals = [x[r] if r != "daily" else x[r][-1] for x in data]
                    scores.append(
                        round(factor * mean(vals), 3) if None not in vals else "-"
                    )
                wins = []
                for r in ("local_stress", "hold"):
                    wins.append(
                        sum(
                            x["rms"] + 1.0e-8 < baseline[k][f]["scores"][r]["rms"]
                            for x, k in zip(data, ks)
                        )
                    )
                print(name, f, tag, len(ks), *scores[:4], *wins, scores[4], *extra)
                if (
                    name == "delayed"
                    and "_" in tag
                    and tag.split("_")[0] not in ("control", "held")
                ):
                    refs = [
                        cases[k][f]["scores"]["control_" + tag.split("_")[-1]]
                        for k in ks
                    ]
                    print(
                        " paired delay",
                        sum(x["rms"] < y["rms"] for x, y in zip(data, refs)),
                        len(ks),
                    )

    print(
        "Transfer. Group, matched count, method, mean issue RMS, wins vs base, held, QUAL. Blank comparator marked by a dash."
    )
    for label in ["portscore", "envelope"]:
        rows = read(label)["rows"]
        for c, p in read("port-predictions").items():
            assert p["train"] == read("envelope-predictions")[c]["train"]
            assert len(p["sources"]) == 4
            print(c, "fit", len(p["eligible"]), "of 43")
        for band in ("whole", "five", "week2"):
            full = [r for r in rows if r["band"] == band]
            assert all(r["n"] >= 24 for r in full)
            paired = [r for r in full if "held" in r["errors"]]
            print(
                label,
                band,
                "coverage",
                len(full),
                "hold",
                len(paired),
                "fitted",
                sum(r["fit"] for r in paired),
            )
            matched = [r for r in paired if "qual" in r]
            assert len(matched) == 21 and all(
                2 <= r["index"] < 10 and r["index"] != 7 for r in matched
            )
            groups = {
                "all": paired,
                "fit": [r for r in paired if r["fit"]],
                "other": [r for r in paired if not 2 <= r["index"] < 10],
                "eight": [r for r in paired if 2 <= r["index"] < 10],
                "matched": matched,
                "strict": [r for r in matched if r["strict"]],
                "port": [r for r in matched if r["index"] == 5],
            }
            for g, subset in groups.items():
                for arm in subset[0]["errors"]:
                    errors = [r["errors"][arm] for r in subset]
                    assert all(math.isfinite(e) for e in errors)
                    wins = [
                        sum(x < r["errors"][f] for x, r in zip(errors, subset))
                        for f in ("base", "held")
                    ]
                    if all("qual" in r for r in subset):
                        wins.append(sum(x < r["qual"] for x, r in zip(errors, subset)))
                    else:
                        wins.append("-")
                    print(
                        label, band, g, len(errors), arm, round(mean(errors), 2), *wins
                    )
    rows = read("delay")["rows"]
    assert all(len(bytes.fromhex(s)) == 32 for s in read("delay-predictions").values())
    print(
        "Earlier launch cutoff, group, arm, multiplier, count, RMS, wins over hydraulic, hold, published QUAL where matched."
    )
    for lag in (0, 1, 6, 24):
        keep = [x for x in rows if x["lag"] == lag]
        for g, subset in {
            "all": keep,
            "strict": [x for x in keep if x["strict"]],
            "matched": [x for x in keep if x["qual"]],
            "port": [x for x in keep if x["index"] == 5],
        }.items():
            for tag in ("tied_agreed", "tied_agreed_range"):
                for i, m in enumerate((0.97, 1.0, 1.03)):
                    errors = [x["errors"][tag][i] for x in subset]
                    wins = [
                        sum(a < x["errors"][r][i] for x, a in zip(subset, errors))
                        for r in ("base", "hold")
                    ]
                    qual = (
                        sum(a < x["qual"] for x, a in zip(subset, errors))
                        if i == 1 and g != "all"
                        else "-"
                    )
                    print(
                        "delay",
                        lag,
                        g,
                        tag,
                        m,
                        len(errors),
                        round(mean(errors), 2),
                        *wins,
                        qual,
                    )


if __name__ == "__main__":
    main()
