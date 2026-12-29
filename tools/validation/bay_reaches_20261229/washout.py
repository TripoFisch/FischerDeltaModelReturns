"""Approximate first-order water ledger with a separate contribution for each entry day."""

import json, sys
import numpy as np
import pandas as pd
from water_weights import transition, history, links, SCR, HERE, save
from region_review import CASES
from meter_ec import digest

GROUPS = [474, 476, 470, 465, 477, 522, 463, 462]


def solve(c):
    st, _ = history(c)
    w, _, g, i, e, tr, clock = st[:7]
    u = g.net
    n = len(u.channel_of)
    j = np.array([str(a) for a in g.channel_ids])[u.channel_of]
    grid = np.column_stack([j == str(a) for a in GROUPS])
    grid = np.column_stack([grid, ~grid.any(1)]).astype(float)
    np.testing.assert_array_equal(grid.sum(1), 1.0)
    sn = tr.c.copy()
    assert np.isfinite(sn).all() and np.min(sn) >= 0
    src = grid * sn[:, None]
    nc = grid.shape[1]
    # First cohort positions, then 14 days. Last column tracks a passive
    # initial colour that is not replaced even if everything else is.
    t = np.column_stack([grid, np.zeros((n, 14)), src, np.ones(n)])
    labels = json.loads((HERE / f"{c}-blind-map.json").read_bytes())["points"]

    def index(ch, x):
        k = g.channel_ids.index(ch)
        return u.first[k] + min(int(x / u.length[k] * u.n[k]), u.n[k] - 1)

    p = [index(j, x) for s, j, x in labels]

    def volume(k):
        return (w.volume[k].astype(float) / u.n)[u.channel_of]

    mass = volume(i) @ t
    start = mass.copy()
    loss = 0.0 * mass
    added = 0.0 * mass
    proof = dict(
        rounding=0.0, substeps=0, residual=0.0, identity=0.0, input_hash=digest(sn)
    )
    pairs = links(u)
    rows = []
    for k in range(i + 1, e + 1):
        h = (clock[k] - clock[i]) / 3600
        day = int(np.ceil(h / 24))
        a = volume(k - 1)
        b = volume(k)
        path = list(transition(w, g, k, pairs, proof))
        for sub, P in enumerate(path):
            z = a + (b - a) * (sub + 1) / len(path)
            v = a + (b - a) * sub / len(path)
            debit = v - z @ P
            assert min(debit / v) > -1e-9
            loss += debit @ t
            t = P @ t
            fresh = 1.0 - P @ np.ones(n)
            assert fresh.min() > -1e-9
            t[:, nc + day - 1] += fresh
            added[nc + day - 1] += z @ fresh
        mass = b @ t
        error = (mass + loss - start - added) / np.maximum(start + added, 1.0)
        proof["residual"] = max(float(abs(error).max()), proof["residual"])
        proof["identity"] = max(
            proof["identity"],
            float(abs(t[:, : nc + 14].sum(1) - 1).max()),
            float(abs(t[:, :nc].sum(1) - t[:, -1]).max()),
        )
        assert t.min() > -1e-8 and t[:, nc + 14 : -1].sum(1).max() <= sn.max() + 1e-5
        if (k - i) % 3 == 0:
            for (label, ch, x), q in zip(labels, p, strict=True):
                z = t[q]
                salt = z[nc + 14 : -1]
                rows.append(
                    dict(
                        case=c,
                        station=label,
                        h=h,
                        day=day,
                        original=z[-1],
                        local=z[GROUPS.index(ch)],
                        recent=z[nc + day - 1],
                        arrived=z[nc : nc + day].sum(),
                        tag_salt=salt.sum(),
                        local_salt=salt[GROUPS.index(ch)],
                        **{
                            "salt_" + str(j): v
                            for j, v in zip([*GROUPS, "else"], salt, strict=True)
                        },
                    )
                )
    assert proof["residual"] < 1e-6 and proof["identity"] < 1e-7
    proof.update(
        initial=start.tolist(),
        end=mass.tolist(),
        custody_out=loss.tolist(),
        custody_in=added.tolist(),
    )
    save(c + "-wash-check.json", proof)
    out = pd.DataFrame(rows)
    out.to_csv(SCR / f"{c}-washout.csv", index=False)
    print(c, proof["residual"], proof["identity"], flush=True)


if __name__ == "__main__":
    for c in sys.argv[1:]:
        solve(c)
