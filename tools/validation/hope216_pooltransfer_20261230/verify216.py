"""Reproduce the guarded synthetic transfer and check all success and failure cases."""

from matrix import HERE, run, sha, save


def report(rows):
    reached = [r for r in rows if r["settled"]]
    earlier = [r for r in rows if not r["settled"]]
    active = [r for r in reached if r["head0"] != 0.0]
    missed = [r for r in active if not r["reversed"]]
    crossed = [r for r in rows if r["reversed"]]
    short = [r for r in rows if r["ratio"] == 0.999]
    fixed = [r for r in rows if r["ratio"] is None]
    assert all(r["settled"] == r["triggered"] for r in rows)
    assert all(r["unchanged"] and r["repeated"] is None for r in earlier)
    assert all(
        r["repeated"] and r["event_flow"] == r["event_head"] == 0 for r in reached
    )
    assert all(r["flow"] == r["head"] == 0 for r in reached)
    assert all(abs(r["event_budget"]) < 1.0e-6 for r in rows)
    assert all(abs(r["event_net"] - r["volume"]) < 1.0e-6 for r in reached)
    assert all(r["event_head"] * r["head0"] > 0.0 for r in earlier)
    assert all(r["settled"] for r in crossed)
    assert all(
        abs(r["arrival_error"]) < max(1.0e-7, 1.0e-9 * r["arrival"]) for r in rows
    )
    assert all(
        r["head0"] == r["event_head"] == r["event_net"] == r["event_flow"] == 0.0
        for r in rows
        if r["head0"] == 0.0
    )
    return dict(
        n=len(rows),
        rest=len(reached) - len(active),
        active_arrivals=len(active),
        unchanged=len(earlier),
        sign_triggered=len(crossed),
        missed_arrival=len(missed),
        fixed_timing_cases=len(fixed),
        fixed_moving_arrivals=sum(r["settled"] and r["head0"] != 0.0 for r in fixed),
        peak_timing_error=max(abs(r["arrival_error"]) for r in rows),
        peak_budget=max(abs(r["event_budget"]) for r in rows),
        peak_early_storage_discrepancy=max(
            abs(r["event_net"] - r["volume"]) for r in earlier
        ),
        peak_at_999=max(abs(r["event_net"] - r["volume"]) for r in short),
        peak_corrected_discrepancy=max(
            abs(r["event_net"] - r["volume"]) for r in reached
        ),
        peak_crossing_only=max(abs(r["crossing_error"]) for r in reached),
        peak_implicit=max(abs(r["implicit_error"]) for r in reached),
        peak_original=max(abs(r["baseline_error"]) for r in reached),
        clipping_budget_failures=sum(
            abs(r["clipped_budget"]) >= 1.0e-6 for r in crossed
        ),
        peak_clipping=max(abs(r["clipped_budget"]) for r in crossed),
    )


def check():
    path = HERE / "matrix.json"
    assert (
        sha(path) == "34118f6d582d29e0677617da547919ff98f327c60cb3c9bf872b89d4eb814ca6"
    )
    values = run()
    rows = values["rows"]
    assert (
        len(rows) == 207
        and len(values["native"]) == 14
        and len(values["negative"]) == 19
    )
    assert all(
        r["status"] == "unsupported" and set(r) == {"status", "reason"}
        for r in values["negative"].values()
    )
    groups = {
        name: report([r for r in rows if r["case"] == name])
        for name in values["config"]
    }
    totals = report(rows)
    assert (totals["rest"], totals["active_arrivals"], totals["unchanged"]) == (
        9,
        124,
        74,
    )
    assert totals["missed_arrival"] == 54 and totals["sign_triggered"] == 70
    assert totals["clipping_budget_failures"] == 64
    # Quantify the branch discontinuity at 0.999 and 1.000 of the arrival time.
    edges = []
    for r in rows:
        if r["ratio"] != 0.999:
            continue
        (next_step,) = [
            s
            for s in rows
            if s["case"] == r["case"] and s["head0"] == r["head0"] and s["ratio"] == 1.0
        ]
        edges.append(
            dict(
                case=r["case"],
                head0=r["head0"],
                t=r["arrival"],
                gap_true_m3=abs(next_step["volume"] - r["volume"]),
                gap_candidate_m3=abs(next_step["event_net"] - r["event_net"]),
            )
        )
    assert len(edges) == 18
    print(totals)
    print(max(edges, key=lambda x: x["gap_candidate_m3"]))
    print(
        "gap of at least one litre over 0.001 T",
        sum(r["gap_candidate_m3"] > 0.001 for r in edges),
    )
    files = {
        p.name: sha(p)
        for p in sorted(HERE.iterdir())
        if p.is_file() and p.name != "checks.json"
    }
    return dict(
        files=files,
        groups=groups,
        totals=totals,
        edge_controls=edges,
        native_comparisons=len(values["native"]),
        unsupported=len(values["negative"]),
    )


if __name__ == "__main__":
    save("checks.json", check())
