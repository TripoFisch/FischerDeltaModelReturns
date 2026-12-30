"""Scoring for newly frozen trajectories with dynamic training closure."""

from outlet_sources import HERE, read, emit, sha
from score_exchange import score, pass_gate


def run():
    data = read(HERE / "dynamic.json")
    static = read(HERE / "shoreline.json")["scores"]
    forecasts = [dict(zip(data["columns"], s, strict=True)) for s in data["forecasts"]]
    invalid = {
        (k["target"], k["training"], k["source"], k["law"])
        for k in data["training"]
        if k["boundary"]
    }

    def failed(r):
        return (r["target"], r["training"], r["source"], r["law"]) in invalid

    output = score(forecasts, failed)
    for source, run in output["scores"].items():
        for day, candidates in run["primary"].items():
            old = static[source]["primary"][day]
            print(source, day)
            for law, r in candidates.items():
                if law in ("previous", "fixed", "gross"):
                    assert r == old[law]
                r["dynamic_fit_failures"] = r.pop("static_failures")
                base = old[law.replace("_large", "")]["direct"]
                r["better_than_static"] = pass_gate(r["direct"], base)
                if law in ("previous", "fixed", "gross"):
                    continue
                tab = r["direct"]
                print(
                    law,
                    tab["wrong"],
                    tab["false"],
                    tab["missed"],
                    "failures",
                    r["dynamic_fit_failures"],
                )
    for row in output["gates"]:
        row["feasible_dynamic"] = row.pop("feasible_static")
    print("passed both direct controls", sum(x["direct_both"] for x in output["gates"]))
    output.update(
        replay_sha256=sha(HERE / "dynamic.json"),
        comparison_sha256=sha(HERE / "shoreline.json"),
    )
    emit(output, "dynamic_shore")


if __name__ == "__main__":
    run()
