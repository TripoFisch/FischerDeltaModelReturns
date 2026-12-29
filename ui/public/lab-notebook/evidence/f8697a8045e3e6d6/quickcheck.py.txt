"""Recompute equal-station-month RMS and event-pooled timing using public summaries."""

import hashlib
import json
from pathlib import Path
from statistics import mean


def read(k):
    return json.loads(Path(k + ".json").read_text())


def fmt(v):
    return "-" if v is None else f"{v:.6g}"


def group(rows):
    answer = {}
    for name in rows[0]["rms"]:

        def reverse(direction, name=name):
            x = [r["timing"][direction] for r in rows]
            n = sum(t["common"] for t in x)
            score = (
                sum(t["mae"][name] * t["common"] for t in x if t["common"]) / n
                if n
                else None
            )
            obs = sum(t["observed"] for t in x)
            hit = sum(t["matched"][name] for t in x)
            extra = sum(t["predicted"][name] for t in x) - hit
            assert hit <= obs and extra >= 0
            return [score, n, hit, obs, extra]

        def average(metric, name=name):
            v = [r[metric][name] for r in rows if name in r.get(metric, {})]
            return mean(v) if v else None

        caught = sum(r["correct"][name] for r in rows)
        predicted = sum(r["opposite"][name] for r in rows)
        observed = sum(r["opposite"]["observed"] for r in rows)
        assert caught <= min(predicted, observed)
        answer[name] = [
            100 * average("rms"),
            average("salt_rms"),
            average("means"),
            *reverse("flood"),
            *reverse("ebb"),
            caught,
            predicted - caught,
            observed - caught,
        ]
    return answer


def main():
    n = 0
    tests = [
        "column-run",
        "depth",
        "front",
        "diffusion",
        "profile",
        "renewal",
        "hybrid",
        "feedback",
        "independence",
        "supply",
        "retest",
    ]
    for k in ["section", "column", "test", *tests]:
        for seal in Path(k + ".sha256").read_text().splitlines():
            digest, file = seal.split()
            assert (
                hashlib.sha256(
                    Path(file).read_bytes().replace(b"\r\n", b"\n")
                ).hexdigest()
                == digest
            ), file
            n += 1
    print("Checksums validated", n)
    expected = read("section")["profiles"]
    ids = {k for k, v in expected.items() if not v.get("missing")}
    print(
        "Eligible second halves. Units cm/s, uS/cm, minutes. Equal campaign RMS, timing weighted by common event count."
    )
    print(
        "method velocity_RMS jump_RMS predicted_jump flood_MAE common matched observed extra ebb_MAE common matched observed extra opposed_hit false missed"
    )
    for k in tests:
        data = read(k)["cases"]
        assert set(data) == ids
        for case, item in data.items():
            n = [r["n"] for r in item["halves"]]
            if k not in ("independence", "retest"):
                assert n == expected[case]["support"]
            assert item["strong"] == all(a >= 0.8 * 1344 for a in n)
            if case.endswith("CM31"):
                assert all("salt_rms" not in r for r in item["halves"])
        for site in ["CM24", "CM31", "TOL"]:
            rows = [
                r["halves"][1]
                for key, r in data.items()
                if key.endswith(site) and (r["strong"] or site == "TOL")
            ]
            assert len(rows) == (3 if site == "CM24" else 2)
            print(
                k,
                site,
                "partial" if site == "TOL" else "eligible",
                len(rows),
                "samples",
                sum(x["n"] for x in rows),
            )
            for label, c in group(rows).items():
                print(label, *[fmt(x) for x in c])
    for k in ["feedback", "supply"]:
        checks = [
            s
            for r in read(k)["cases"].values()
            for s in r["stats"].values()
            if "max_half_residual" in s
        ]
        for key, limit in [
            ("max_half_residual", 1e-10),
            ("mean_speed", 1e-10),
            ("mean_salt", 1e-7),
        ]:
            val = max(r[key] for r in checks)
            assert val <= limit
            print(k, key, fmt(val))


if __name__ == "__main__":
    main()
