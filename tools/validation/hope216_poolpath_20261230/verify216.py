"""Timing, event continuity, partition invariance and conservation checks."""

from compare_paths import HERE, run, save, sha, PARTS


def metrics(xs):
    return {
        key: max(abs(x[key]) for x in xs)
        for key in ("head", "flow", "water", "budget", "arrival", "duration")
    }


def details(rows, indices):
    runs = [rows[i] for i in indices]
    summary = {}
    for j, n in enumerate(PARTS):
        group = [v["parts"][j] for v in runs]
        peak = metrics(group)
        summary[n] = peak
        for k, bound in [
            ("head", 1.0e-10),
            ("flow", 1.0e-8),
            ("water", 1.0e-6),
            ("budget", 1.0e-6),
            ("arrival", 1.0e-7),
            ("duration", 1.0e-7),
        ]:
            assert peak[k] < bound, (n, k, peak[k])
    return summary


def check():
    result, prior = run()
    r = result["rows"]
    ref = prior["rows"]
    assert len(prior["native"]) == 14 and len(prior["negative"]) == 19
    assert all(v["status"] == "unsupported" for v in result["negative"].values())
    assert [x["source_row"] for x in r] == list(range(len(ref)))
    all_rows = details(r, range(len(r)))
    partition_max = {
        k: max(abs(s[k] - v["parts"][0][k]) for v in r for s in v["parts"][1:])
        for k in ("water", "head", "flow")
    }
    assert (
        partition_max["water"] < 1.0e-6
        and partition_max["head"] < 1.0e-10
        and partition_max["flow"] < 1.0e-8
    )
    subsets = {}
    for key in ["orifice", "breach", "asymmetric", "fixed", "arrival", "before"]:
        indices = [
            i
            for i, row in enumerate(ref)
            if (
                row["case"] == key
                or (key == "fixed" and row["ratio"] is None)
                or (key == "arrival" and row["settled"])
                or (key == "before" and not row["settled"])
            )
        ]
        subsets[key] = dict(
            count=len(indices),
            peak=details(r, indices),
            prior_switch=max(
                abs(ref[i]["event_net"] - ref[i]["volume"]) for i in indices
            ),
            prior_discrete=max(abs(ref[i]["baseline_error"]) for i in indices),
        )
    edges = []
    for j, row in enumerate(ref):
        if row["ratio"] != 0.999:
            continue
        (i,) = [
            i
            for i, s in enumerate(ref)
            if s["case"] == row["case"]
            and s["head0"] == row["head0"]
            and s["ratio"] == 1.0
        ]
        reference = ref[i]["volume"] - row["volume"]
        earlier = ref[i]["event_net"] - row["event_net"]
        new = [
            s["net"] - t["net"]
            for s, t in zip(r[i]["parts"], r[j]["parts"], strict=True)
        ]
        edges.append(
            dict(
                case=row["case"],
                head0=row["head0"],
                earlier=earlier,
                truth=reference,
                continuous=new,
            )
        )
    assert len(edges) == 18
    peak_gap = max(abs(t - v["truth"]) for v in edges for t in v["continuous"])
    assert peak_gap < 1.0e-6
    body = dict(
        all=all_rows,
        partitions=partition_max,
        groups=subsets,
        pairs=edges,
        pair_error=peak_gap,
        native=len(prior["native"]),
        rejected=len(prior["negative"]),
    )
    print("peaks", all_rows, "partition", partition_max)
    print("edge", peak_gap, max(edges, key=lambda v: abs(v["earlier"])))
    print(
        "fixed", subsets["fixed"]["count"], "max past", subsets["fixed"]["prior_switch"]
    )
    return body


if __name__ == "__main__":
    obj = check()
    obj["files"] = {
        p.name: sha(p)
        for p in sorted(HERE.iterdir())
        if p.is_file() and p.name != "checks.json"
    }
    save("checks.json", obj)
