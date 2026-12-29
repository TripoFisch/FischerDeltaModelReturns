"""Check paired regional impacts and closure against both hydraulic references."""

import sys
import numpy as np
from common_screen import screen, HERE, pair, read, save
from store_check import grade
from signed_transport import net_volume
from liberty_test import BASE


def review(label, arms, reference=None):
    included = [BASE, *arms]
    controls = ["prior", BASE]
    if reference and reference not in arms:
        included.append(reference)
    checks = screen("water" + label, included, 310, True)
    pairs = read(HERE / ("water" + label + "-paired.json"))["stats"]
    scores = read(HERE / ("water" + label + "-scores.json"))
    signed = net_volume(["loopzero", *included])
    for c in pair.CASES:
        with pair.get(c, "prior") as z, pair.get(c, "loopzero") as test:
            np.testing.assert_array_equal(z["t"], test["t"])
            np.testing.assert_array_equal(z["y"], test["y"])
    save(label + "-signed.json", signed)
    flows = {a: read(HERE / (a + "-flow.json")) for a in included}

    def stats(gauge, name, key):
        if name == "prior":
            return [block[str(gauge)][0][key] for block in flows[BASE].values()]
        return [block[str(gauge)][1][key] for block in flows[name].values()]

    def rmse(gauge, name):
        return np.array([z["rmse"] for z in stats(gauge, name, "error")])

    def turnover(gauge, name):
        return np.median(stats(gauge, name, "absolute_minutes"))

    def net(name):
        key = name if name != "prior" else "loopzero"
        return np.array([row["310"][key]["error_m3"] for row in signed.values()])

    results = {}
    for a in arms:
        clean = {}
        for c in pair.CASES:
            law = read(HERE / (c + "-" + a + "-law.json"))
            clean[c] = not (law["negative"] or law["bad"])
        out = results[a] = dict(direction=clean)
        for ref in controls + ([reference] if reference and reference != a else []):
            d = grade(scores, pairs, ref, a)
            for k in ("site", "early", "median", "wins", "second"):
                d.pop(k)
            d["salt_site_310"] = checks[a]["targets"][
                str(310) if "310" in checks[a]["targets"] else 310
            ]["whole"]
            d["water"] = {}
            for ch in (106, 144, 310, 430):
                before, after = rmse(ch, ref), rmse(ch, a)
                r = d["water"][ch] = dict(
                    median=[np.median(before), np.median(after)],
                    maximum=max(after / before - 1),
                    reversal=[turnover(ch, ref), turnover(ch, a)],
                )
                r["safe"] = bool(
                    r["maximum"] <= 0.05 and r["reversal"][1] - r["reversal"][0] <= 15
                )
            initial, final = d["water"][310]["median"]
            good = all(r["safe"] for r in d["water"].values())
            d["volume"] = int((abs(net(a)) <= abs(net(ref))).sum())
            s = pairs["whole"]
            d["matched"] = s[a]["mean_rmse"][a] - s[ref]["mean_rmse"][ref]
            d["passed"] = bool(
                good
                and final < initial
                and d["volume"] >= 4
                and d["safe"]
                and d["qual"]
                and d["matched"] < 0
                and all(clean.values())
            )
            out[ref] = d
        r = out["prior"]
        b = r["bands"]["whole-all"]
        out["accepted"] = all(x["passed"] for k, x in out.items() if k != "direction")
        print(
            a,
            out["accepted"],
            all(clean.values()),
            round(r["water"][310]["median"][1], 3),
            r["volume"],
            b["worst"],
            len(b["losses"]),
        )
    save(label + "-checks.json", results)


if __name__ == "__main__":
    review(sys.argv[1], sys.argv[2:], "meshfull" if sys.argv[1] == "mesh" else None)
