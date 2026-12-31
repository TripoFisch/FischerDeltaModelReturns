"""Test whether past local changes outlasted the next tide before using them."""

import argparse
import json
from contextlib import closing
from pathlib import Path

import numpy as np
import salt_edge as earlier
from salt_edge import b, baselines, contest, digest, dump

PRIOR = "76e782117b0cd7dc817fe9599cc0e707e2f99734448ce58748ba3cfd4cee6edd"
METHODS = ("recent_ls", "phase_ls", "recent_middle", "phase_middle", "joint_carry")


def retained(x, y, robust=False):
    if len(x) < 12:
        return 0.0
    fits = []
    parts = np.array_split(np.stack((x, y), axis=1), 2)
    for chunk in parts:
        a, c = chunk.T
        if not np.any(a):
            return 0.0
        if robust:
            sel = a != 0
            slope = np.median(c[sel] / a[sel])
        else:
            slope = (a @ c) / (a @ a)
        fits.append(float(np.clip(slope, 0, 1)))
    scale = min(fits)
    for chunk in parts:
        a, c = chunk.T
        if np.sum((scale * a - c) ** 2) >= np.sum(c**2):
            return 0.0
    return scale


def learn(h):
    rows = []
    for i in range(25, len(h) - 24, 25):
        older = h[i : i + 25]
        newer = h[i - 25 : i]
        if min(np.isfinite(z).sum() for z in (older, newer)) < 20:
            continue
        terms = earlier.recent(h[i:])
        if terms is not None:
            rows.append(
                (terms[0], terms[-1], np.nanmedian(newer) - np.nanmedian(older))
            )
    if not rows:
        return [0.0, 0.0, 0.0, 0.0], 0
    a, c, y = np.array(rows).T
    return [retained(z, y, robust) for robust in (False, True) for z in (a, c)], len(y)


def transfer(values, weights):
    step = [values[i] * w for w, i in zip(weights, [0, 3, 0, 3], strict=True)]
    return [*step, earlier.same_step(step[:2])]


def proposals(t, x, issue, targets):
    terms = earlier.changes(t, x, issue, targets)
    if not terms:
        return {}
    fit = baselines.fit_tide(t, x, issue)
    h = b.bins(t, x - baselines.harmonics(t - issue)[:, 1:] @ fit[0][1:])
    weights, n = learn(h)
    return {
        "prior": terms,
        "weights": weights,
        "blocks": n,
        "new": {s: transfer(z, weights) for s, z in terms.items()},
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("ledger", "prior", "first", "dest"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    f = a.prior / "forecast.jsonl"
    assert digest(f) == b.PIN and digest(a.first / "edge.jsonl") == PRIOR
    with closing(contest._read_only(a.ledger)) as db:
        trial = {
            (r["issue"], r["site"], r["quantity"]): r["widths"]
            for r in b.lock(db, f, estimator=proposals)
        }
    saved = []
    support = []
    for line, old in zip(f.open(), (a.first / "edge.jsonl").open(), strict=True):
        r = json.loads(line)
        uid = (r["issue"], r["site"], r["param"])
        header = {k: r[k] for k in ("issue", "site", "param")}
        d = trial.get(uid, {})
        assert {
            **header,
            "changes": earlier.apply(r, d.get("prior", {})),
        } == json.loads(old)
        saved.append(
            {**header, "changes": earlier.apply(r, d.get("new", {}), methods=METHODS)}
        )
        support.append(
            {
                **header,
                "blocks": d.get("blocks", 0),
                **dict(zip(METHODS[:4], d.get("weights", [0.0] * 4), strict=True)),
            }
        )
    assert len(saved) == 875
    a.dest.mkdir(mode=0o700)
    dump(a.dest / "edge.jsonl", saved)
    (a.dest / "response.json").write_text(
        json.dumps(support, indent=2, allow_nan=False) + "\n"
    )
    report = {
        "starts": len(saved),
        "prior": PRIOR,
        "sha256": digest(a.dest / "edge.jsonl"),
        "response": digest(a.dest / "response.json"),
    }
    dump(a.dest / "edge.json", [report])
    print(report)


if __name__ == "__main__":
    main()
