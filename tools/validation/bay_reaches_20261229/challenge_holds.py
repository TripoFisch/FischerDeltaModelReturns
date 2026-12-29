"""Compare the original and the challenged meter information without moving a target."""

import json, numpy as np
from region_review import assembly, CASES, csv_rows, HERE, save
import coupled
from issue_stress import ARMS


def run():
    rows = []
    for c in CASES:
        source = coupled.history(c)[0][7]
        h, y, b, names, model = assembly(c, ARMS)
        mapping = {"Old R at Highway 4": "OH4", "Victoria Canal near Byron": "VCU"}
        indices = [names.index(mapping.get(v[0], v[0])) for v in source]
        assert sorted(indices) == [0, 1] + list(range(10, 43))
        for a in ARMS:
            d = json.loads((HERE / (c + "-" + a + "-trial.json")).read_text())
            np.testing.assert_allclose(
                b[indices], np.array(d["known"], float), equal_nan=True
            )
            altered = b.copy()
            altered[indices] = np.array(d["updated"], float)

            def error(v):
                return np.sqrt(np.mean((y[good, j] - v) ** 2))

            for j, name in enumerate(names):
                good = np.isfinite(y[:, j])
                if good.sum() < 24:
                    continue
                rows.append(
                    dict(
                        case=c,
                        arm=a,
                        name=name,
                        kept=j in indices,
                        start=b[j] if np.isfinite(b[j]) else None,
                        challenged=altered[j] if np.isfinite(altered[j]) else None,
                        original=error(b[j]) if np.isfinite(b[j]) else None,
                        updated=error(altered[j]) if np.isfinite(altered[j]) else None,
                        candidate=error(model[a][good, j]),
                        control=error(model["prior"][good, j]),
                    )
                )
    csv_rows("challenge-holds", rows)
    result = {}
    for a in ARMS:
        eligible = [r for r in rows if r["arm"] == a]
        d = result[a] = {}
        for k in ["original", "updated"]:
            q = [r for r in eligible if r[k] is not None]
            d[k] = dict(
                n=len(q),
                beats=sum(int(r["candidate"] < r[k]) for r in q),
                hold=np.mean([r[k] for r in q]),
            )
        d["improved_cases"] = [
            c
            for c in CASES
            if np.mean(
                [r["candidate"] / r["control"] for r in eligible if r["case"] == c]
            )
            < 1
        ]
        print(
            a,
            d["original"]["beats"],
            d["updated"]["beats"],
            d["updated"]["n"],
            len(d["improved_cases"]),
        )
    save("challenge-holds.json", result)


if __name__ == "__main__":
    run()
