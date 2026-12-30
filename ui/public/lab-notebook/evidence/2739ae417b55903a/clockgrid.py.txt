"""Cross two independent presentation delays without changing the launch."""

import numpy as np
from campaign import LAYOUT, TARGETS, report
from dailyrange import fast_terms, fit
from gapbridge import predictors
from heatimpulse import evolve, infer, response
from networklag import SITES, clip, latest, regular, setup, transferred
from thermfront import centre

SYNC = tuple((h, h) for h in range(5))
CROSS = ((0, 4), (4, 0))
OMIT = (0, 4)
METHODS = ["channel", "damped", *[f"hold{i}" for i in range(1, 5)]]
for i, j in SYNC + CROSS:
    METHODS.append(f"h{i}{j}")
for h in OMIT:
    METHODS.extend(f"h{h}{h}x{s}" for s in SITES)


def donor_inputs(x, data, h):
    issue = int(x["history"][-1])
    available = clip(x["history"], x["observed"], issue - 3600 * h)
    delivered = (
        regular(data, available)
        if h == 0
        else predictors(data, available, 4 * h)[0]["model"]
    )
    cols = {LAYOUT[s]["channel"]: j for j, s in enumerate(TARGETS)}
    return delivered, infer(x, delivered, cols)


def local_state(x, h):
    issue = int(x["history"][-1])
    cutoff = issue - 3600 * h
    measured = clip(x["history"], x["observed"], cutoff)
    local = {}
    for j, s in enumerate(TARGETS):
        t, v = latest(x["history"], measured[:, j], cutoff)
        if t is None:
            continue
        fast = fit((x["history"] - issue) / 3600, measured[:, j])
        curve = (
            None
            if fast is None
            else fast_terms(
                (x["times"] - issue) / 3600, (t - issue) / 3600, fast[0], None
            )["combined"]
        )
        local[s] = (v, curve, t)
    return local


def compute(d):
    proof, x, data = setup(d)
    patterns = {h: local_state(x, h) for h in range(5)}
    arrivals = {h: donor_inputs(x, data, h) for h in range(5)}
    proof["counts"] = {str(h): len(v[0]) for h, v in arrivals.items()}
    proof["targets"] = {}
    output = {}
    for j, s in enumerate(TARGETS):
        if any(s not in p for p in patterns.values()):
            continue
        code = LAYOUT[s]["channel"]
        y = x["temperature"][:, j]
        g = x["derivative"][:, j]
        depth = x["depth"][:, j]
        f = x["remaining"][:, j]
        a, _ = response(g, depth)
        raw = arrivals[0][0]
        _, old = transferred(
            y, patterns[0][s][0], f, [raw[c] for c in sorted(raw) if c != code]
        )
        out = {"channel": y, "damped": old}
        for h in range(1, 5):
            out["hold" + str(h)] = np.full_like(y, patterns[h][s][0])
        logs = {"times": [patterns[h][s][2] for h in range(5)], "fallback": []}
        for donor_h, local_h in SYNC + CROSS:
            q = arrivals[donor_h][1]
            anchor, fast, _ = patterns[local_h][s]
            omissions = [None]
            if donor_h == local_h and local_h in OMIT:
                omissions.extend(SITES)
            for missing in omissions:
                block = {code}
                key = f"h{donor_h}{local_h}"
                if missing is not None:
                    block.add(LAYOUT[missing]["channel"])
                    key += "x" + missing
                others = [q[c]["tendency"] for c in sorted(set(q) - block)]
                if len(others) < 3:
                    logs["fallback"].append(key)
                    out[key] = anchor + (y - y[0])
                    continue
                movement = evolve(np.median(others, axis=0), a, np.ones_like(a))
                shift = fast
                if fast is None:
                    logs["fallback"].append(key)
                    delta = y - centre(y)
                    shift = delta - delta[0]
                out[key] = y + f * (anchor + shift + movement - y)
        output[s] = {k: out[k] for k in METHODS}
        proof["targets"][s] = logs
    return output, x["times"], proof


if __name__ == "__main__":
    report("clockgrid", METHODS, compute)
