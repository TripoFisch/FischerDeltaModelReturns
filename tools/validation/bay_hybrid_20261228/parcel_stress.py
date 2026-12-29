"""Vary issue measurements only, always pairing against the same input history."""

from unittest.mock import patch
import sys
import issue_water as iw
import paired_review as p
from compare_west import broad


def sources():
    for k in (90, 229, 274, 279, 117):
        for name, scale in (("high", 1.03), ("low", 0.97)):
            yield name + str(k), {k: scale}


def run(c):
    for shift, title in ((1, "plus"), (-1, "minus")):
        iw.replay(c, "passes", "move" + title, shift=shift)
    for label, scale in sources():
        iw.replay(c, "identity", label + "base", scales=scale)
        iw.replay(c, "passes", label + "test", scales=scale)


def assess():
    summary = {}
    allarms = ["moveplus", "moveminus"] + [
        s + k for s, _ in sources() for k in ("base", "test")
    ]
    results = p.truth(allarms)
    data = {}
    with patch.object(p.ts, "get", p.get):
        for c in p.CASES:
            data[c] = p.ts.evaluate(c, allarms)[0]
    for label, ref, arm in [
        ("plus", "prior", "moveplus"),
        ("minus", "prior", "moveminus"),
    ] + [(n, n + "base", n + "test") for n, _ in sources()]:
        records = {}
        diff = []
        for c in p.CASES:
            with p.get(c, ref) as r, p.get(c, arm) as a:
                diff.append(float(abs(a["y"] - r["y"]).max()))
            records[c] = {
                k: {s: {**z, "prior": z[ref]} for s, z in band.items()}
                for k, band in data[c].items()
            }
        d = broad(records, arm)

        def eligible(k, x):
            return (
                not x["losses"]
                and x["new"] >= x["control"]
                and (
                    not k.startswith(("whole-", "week2-"))
                    or max(x["mean"], x["median"]) <= 1e-10
                )
            )

        d["losses"] = [k for k, x in d["bands"].items() if not eligible(k, x)]
        d["active"] = dict(zip(p.CASES, diff, strict=True))
        d["rank"] = {
            k: [r[n]["wins"] for n in (ref, arm)] for k, r in results["stats"].items()
        }
        d["pass"] = not d["losses"] and all(a <= b for a, b in d["rank"].values())
        summary[label] = d
        print(label, d["pass"], round(max(diff), 3), d["losses"][:1])
    p.save("parcel-robustness.json", summary)
    p.save("parcel-paired.json", results)


if __name__ == "__main__":
    if sys.argv[1] == "scores":
        assess()
    else:
        run(sys.argv[1])
