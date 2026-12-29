"""Resample the same water at independently published along-channel positions."""

import json
import sys
import numpy as np
from local_trials import start, rt, HERE, save
from paired_review import metrics


def probe(c):
    st, proof, obs, _ = start(c)
    w, src, g, i, last, tr, clock, *_ = st
    rows = {}
    tests = []
    for k, r in json.loads((HERE / "west-pins.json").read_text()).items():
        col = [t[0] for t in obs].index(r["name"])
        name, idx, x = obs[col]
        assert g.channel_ids[idx] == r["channel"] and abs(r["x"] - x) < 1.0e-4
        pos = rows[k] = {"name": name, "col": col, "nominal": x, "cases": {}}
        for a in [r["agency"], r["original"], *r["alternatives"]]:
            row = pos["cases"][a["label"]] = dict(
                x=a["x"], allowed=a["eligible"], flags=a["flags"], kind=a["kind"]
            )
            if not a["eligible"]:
                continue
            row["output"] = len(tests)
            tests.append((a["label"], idx, a["x"]))
    rr, full, _, b = rt.qd.run(w, src, g, i, last, obs + tests, every=3, start=tr)
    with np.load(rt.HERE / (c + "-margin.npz")) as z:
        np.testing.assert_array_equal(z["t"], clock[rr])
        np.testing.assert_array_equal(z["y"], full[:, : len(obs)])
    assert np.isfinite(full).all() and abs(b["unaccounted"] / b["mass_start"]) < 1e-6
    with np.load(rt.PRIOR / (c + "-observed.npz")) as z:
        np.testing.assert_array_equal(clock[rr], z["t"])
        for k, r in rows.items():
            j = r["col"]
            o = z["actual"][:, j]
            h = z["hold"][j]
            ok = np.isfinite(o)
            r["readings"] = int(ok.sum())
            if ok.sum() < 24:
                continue
            r.update(
                reference=metrics(full[ok, j], o[ok]),
                hold=metrics(h, o[ok]) if np.isfinite(h) else None,
            )
            for item in r["cases"].values():
                if item["allowed"]:
                    x = full[ok, len(obs) + item["output"]]
                    item.update(
                        score=metrics(x, o[ok]),
                        change=float(abs(x - full[ok, j]).max()),
                    )
    save(c + "-survey.json", dict(positions=rows, budget=b))
    np.savez_compressed(
        HERE / (c + "-survey.npz"), t=clock[rr], extra=full[:, len(obs) :]
    )
    print(c, "supported", len(tests))


if __name__ == "__main__":
    probe(sys.argv[1])
