"""Fixed development folds used before later-season testing."""

from archives import BASE, digest, emit
from series import training
from spatial import excluded, report, judge
from fringe_core import checks


def run():
    data = training()
    arms, gates = excluded(data)
    cases = judge(data, arms)
    totals, accepted = report(cases)
    # Save the per-date false-wet and missed-wet counts. The other counts are
    # fixed across methods for the same date and optical rule.
    compressed = {}
    for date, row in cases.items():
        new = compressed[date] = dict(q=row["q"], stage=row["stage"], errors={})
        for op, methods in row["errors"].items():
            new["errors"][op] = dict(
                support=methods["original"][:2],
                mistakes={k: v[2:4] for k, v in methods.items()},
            )
    return dict(
        checks=checks(),
        origin=digest(BASE / "training.json"),
        gates=gates,
        totals=totals,
        definitions={
            "support": ["count", "wet"],
            "mistakes": ["false_wet", "false_dry"],
        },
        passing=accepted,
        dates=compressed,
    )


if __name__ == "__main__":
    r = run()
    print("accepted", r["passing"])
    for period in ("all", "high", "moderate", "low"):
        for mode, record in r["totals"][period].items():
            print(
                period,
                mode,
                record["n"],
                record["pixels"],
                {
                    k: v
                    for k, v in record["wrong"].items()
                    if k
                    in (
                        "original",
                        "static",
                        "switch_block",
                        "switch_combined",
                        "one_frequency_visible",
                        "two_frequency_visible",
                        "one_frequency_routed_bank",
                    )
                },
            )
    emit(r, "allocation")
