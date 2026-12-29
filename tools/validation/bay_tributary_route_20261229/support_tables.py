"""Put each support sensitivity beside the original without changing a score."""

from route_inputs import HERE, read
from route_tables import table, value


def run():
    parts = [
        "# Three views of the same transfer",
        "Errors are in m³/s. Primary keeps the strict hourly histories. Events adds exact on-hour observations on unsupported days. History also permits an older daily reading to initialize the model. Missing targets never become estimates. A change in sample size can change both forecast and reference errors. Compare only within each block.",
    ]
    for prefix, heading in (
        ("", "Primary"),
        ("events-", "Events"),
        ("history-", "History"),
    ):
        for setname, subset in [
            ("full-14", "all cycles"),
            ("rain-14", "weather cycles"),
            ("rain-9", "weather cycles on common deterministic coverage"),
        ]:
            s = read(prefix + "score-test-" + setname)
            rows = []
            for k in [
                "hold",
                "prior",
                "det",
                "mean",
                "median",
                "mean-fitted",
                "mean-winter-capped",
                "local-direct-linear",
                "local-growing-tank",
                "motion-winter-capped",
                "stage",
                "soilstage",
                "agree",
            ]:
                q = s["points"].get(k)
                if q is None:
                    continue
                a = q["all"]
                rows.append(
                    [
                        k,
                        a["n"],
                        value(a, "mae"),
                        value(a),
                        value(q["w2"]),
                        value(q["d14"]),
                        *[value(z) for z in q["sites"].values()],
                        value(q["low"]),
                        value(q["high"]),
                    ]
                )
            parts.append(
                table(
                    heading + ", " + subset,
                    "Estimate | Pairs | MAE | RMSE | After 7 | Day 14 | Bend | Colusa | Wilkins | −5% flow | +5% flow",
                    rows,
                )
            )
    (HERE / "transfer-summary.md").write_text("\n\n".join(parts) + "\n")


if __name__ == "__main__":
    run()
