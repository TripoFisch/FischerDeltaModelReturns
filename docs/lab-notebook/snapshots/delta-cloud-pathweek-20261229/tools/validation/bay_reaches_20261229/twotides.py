"""Combine two prior-only weights on their uncovered support."""

from stability import (
    fields,
    SHIFTS,
    C,
    archived,
    history,
    admit,
    SCR,
    HERE,
    D,
    save,
    run,
)
import numpy as np, json, sys
from meter_ec import digest


def make(c):
    def arrays(group):
        with np.load(SCR / group / (c + "-weights.npz")) as q:
            return {k: q[k] for k in q.files}

    steady = arrays("stability")
    moving = arrays("passage")
    proof = {}
    tags = {}

    def apply(x, y):
        return x + (1.0 - x[1]) * y

    if c == C:
        st = archived()
    else:
        st, _ = history(c)
    zero = steady["onlymud"] * 0
    known = steady["onlymud"]
    for k, signal in [
        ("medflow", moving["floatmedhalf"]),
        ("returnflow", moving["pasthalf"]),
    ]:
        np.testing.assert_array_equal(apply(signal, zero), signal)
        np.testing.assert_array_equal(apply(zero, signal), signal)
        a = apply(signal, known)
        b = apply(known, signal)
        tags.update({k: a, k + "outer": b, k + "mean": 0.5 * (a + b)})
    if c != C:
        with np.load(SCR / f"{c}-antecedents.npz") as f:
            obs = f["E"]
        with np.load(SCR / f"{c}-mud-past.npz") as f:
            model = f["sample"]
        local, proof = fields(st, zero, obs, model, SHIFTS)
        np.testing.assert_array_equal(known, local["leastref"])
        changed = arrays("renew")
        step = arrays("shake")
        frac = arrays("echo")["echofrac"]
        tags.update(
            fractionflow=apply(frac, known),
            fractionflowouter=apply(known, frac),
            fractionflowmean=0.5 * (apply(frac, known) + apply(known, frac)),
        )
        for k, v in dict(
            up="up", low="down", slow="late", fast="early", map="cell", swap="", anti=""
        ).items():
            extra = local["least" + k]
            for key, value in [
                ("robust", changed["med" + v] if v else moving["floatmedhalf"]),
                ("priorfrac", step["frac" + v] if v else frac),
            ]:
                tags[key + k] = apply(value, extra)
    admit.pack("twotides", c, st, dict(index=np.array([], int)), tags, proof)
    if c == C:
        from september_predict import forecast

        for k, u in tags.items():
            z, r = forecast(st, C, k, u)
            np.savez_compressed(D / (k + "-prediction.npz"), forecast=z)
            save("september-" + k + "-forecast.json", r)
            print(k, r["residual"], flush=True)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        make(sys.argv[1])
    else:
        run(sys.argv[1], sys.argv[2:], "twotides")
