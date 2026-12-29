"""Score the frozen follow-up hypotheses over exactly the prior support."""

import numpy as np
from launches import DATES, TRACE, content, read
from score import BANDS, labels, measures, timestamp, vrow

from forecast import CASES
from paired import compact


def study():
    register = read("further.json")
    assert register["denied"] == 12
    older = {(r["case"], r["index"], r["band"]): r for r in read("paired.json")["rows"]}
    records = []
    tests = []
    names = [
        "travel",
        "product",
        "productFade",
        "cross",
        "square",
        "midpoint",
        "medians",
        "supported",
        "equal",
    ]
    for c in DATES:
        clock = timestamp(c)
        lead = (clock - clock[0]) / 3600.0 + 0.25
        for case in CASES:
            with np.load(TRACE / f"further-{c}-{case}.npz") as z:
                pred = dict(z)
            assert content(pred) == register["records"][c][case]["sha"]
            np.testing.assert_array_equal(pred.pop("utc"), clock)
            y, _, _ = labels(c)
            for band, (lo, hi) in BANDS.items():
                if case != "nominal" and band == "d14":
                    continue
                mask = ((lead > lo) & (lead <= hi))[:, None] & np.isfinite(y)
                count = mask.sum(axis=0)
                scores = measures(pred, y, mask)
                for j in np.flatnonzero(count >= 24):
                    j = int(j)
                    old = older[c, j, band]
                    assert int(count[j]) == old["n"]
                    rms = vrow(scores, j, 0)
                    if case == "nominal":
                        for k, ref in [
                            ("travel", "main"),
                            ("product", "product"),
                            ("earlier", "earlier"),
                        ]:
                            assert abs(rms[k] - old["rms"][ref]) < 0.0001
                        records.append(
                            {"case": c, "index": j, "band": band, "rms": rms}
                        )
                    else:
                        tests.append([c, j, band, case, *[rms[k] for k in names]])
    assert len(older) == len(records)
    compact("probes", {"rows": records})
    compact(
        "disturb", {"header": ["case", "index", "band", "cut", *names], "rows": tests}
    )


if __name__ == "__main__":
    study()
