"""Transport the reliability estimate without any outcomes from the target site."""

import readout as earlier_run
from readout import (
    BANDS as BANDS,
    HERE,
    SCR,
    SHORT as SHORT,
    digest,
    driver,
    json,
    labels as labels,
    np,
    old as old,
    package,
    pd as pd,
    pr as pr,
    prior_inputs,
    save,
    sqlite3,
    timeseries,
    uniform_filter1d,
)
from confidence import infer, assess

proxy = SCR / "confidence-transfer"
proxy.mkdir(exist_ok=True)


def transfer():
    meta = json.loads((HERE / "common-readout.json").read_bytes())
    final = {}
    for c, block in meta.items():
        with np.load(earlier_run.proxy / (c + ".npz")) as f:
            src = dict(f.items())
        assert {k: digest(a) for k, a in src.items()} == block["hash"]
        stamp = prior_inputs(c, "prior")[3]
        h = (stamp - stamp[0] + 900) / 3600
        conn = sqlite3.connect(
            (package(c) / "gauges.sqlite").as_uri() + "?mode=ro&immutable=1", uri=True
        )
        pre = driver.Readings(conn)
        physical = src["steady_ideal_tide"]
        seen = {}
        out = {"steady_ideal_tide": physical}
        for issue in block["issues"]:
            a = timeseries(pre, issue["site"], int(stamp[0]) - 900)[-96 * 29 :]
            assert digest(a) == issue["history"]
            j = issue["index"]
            w = infer(a, h)
            pred, _ = assess(a, h)
            np.testing.assert_allclose(
                pred["normal"], src["meter_ratio"][:, j], atol=1e-9
            )
            for k, x in pred.items():
                out.setdefault("meter_" + k, np.full_like(physical, np.nan))[:, j] = x
            seen[issue["site"]] = w
            f = physical[:, j]
            other = src["meter_harmonic"][:, j]
            gap = other - f
            delta = 0.5 * (gap - uniform_filter1d(gap, 99, mode="reflect"))
            for k, r in {**w, "inverse": 1 - w["normal"], "original": 1.0}.items():
                for label, p in [("level", 0.5 * gap), ("phase", delta)]:
                    z = np.maximum(0, f + r * p)
                    out.setdefault(label + "_" + k, physical.copy())[:, j] = z
                    m = out.setdefault(label + "blind_" + k, physical.copy())
                    if not 2 <= j < 10:
                        m[:, j] = z
        conn.close()
        np.savez_compressed(proxy / (c + ".npz"), **out)
        final[c] = dict(used=seen, hash={k: digest(a) for k, a in out.items()})
    save("confidence-readout.json", final)


if __name__ == "__main__":
    transfer()
