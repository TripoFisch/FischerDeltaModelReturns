"""Track the predeclared daily, uncertainty and alert criteria separately."""



def rule(tables, reference, stress, alarm, interval):
    full = tables["full"]
    late = tables["late"]
    prior = tables["prior"]

    def beat(d, k, l):
        pair = d[l]["scores"]
        return pair[k]["rmse"] < min(pair[z]["rmse"] for z in ("mean", "hold")) - 1e-10

    outcomes = {}
    for k in full["all"]["scores"]:
        if k in ("mean", "hold"):
            continue
        tests = {l: beat(full, k, l) for l in ("all", "day14")}
        tests["late"] = beat(late, k, "all")
        for l in ("all", "day14"):
            tests["prior_" + l] = (
                prior[l]["scores"][k]["rmse"] <= reference[l]["paired"] + 1e-10
            )
        for m in ("civil", "embargo"):
            tests[m] = beat(stress[m]["temperature"], k, "all")
        for a in ("hours", "mean"):
            tests["alarm_" + a] = all(
                alarm["scores"][k][a][b] <= alarm["scores"]["mean"][a][b]
                for b in ("miss", "false")
            )
        uncertainty = {}
        for l in ("all", "day14"):
            row = interval[k][l]
            ref = interval["mean"][l]
            uncertainty[l] = (
                0.75 <= row["coverage"] <= 0.85
                and row["interval_score"] < ref["interval_score"]
                and row["brier"] <= ref["brier"]
            )
        outcomes[k] = {
            "tests": tests,
            "uncertainty": uncertainty,
            "pass": all(tests.values()),
            "pass_uncertainty": all(uncertainty.values()),
        }
    return outcomes
