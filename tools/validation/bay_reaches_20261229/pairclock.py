"""Conservative face-local decay experiment on the locked start fields."""

from timeclock import (
    HERE,
    HIST,
    MethodType,
    Path as Path,
    SCR,
    clock_table,
    design,
    history as history,
    inspect,
    json,
    kernel,
    np,
    package as package,
    pd,
    save,
    sc,
    sha256,
    sys,
    textwrap,
)
import september as sep, september_predict as sp
from meter_ec import digest
from unittest.mock import patch
from contextlib import chdir


def theta_pair(r):
    # Exact integration of an isolated pair at fixed volumes.
    small = r < 0.0001
    mask = np.where(small, 1.0, r)
    t = np.where(
        small,
        0.5 + r * (1.0 / 12.0 - r * r / 720.0),
        -1.0 / np.expm1(-mask) - 1.0 / mask,
    )
    return np.maximum(0.5, t)


def pair_clock(ledger, kind, net, ex, v0, v1, vmin, out, dt, s):
    a, b = net.face_left, net.face_right
    v = (v0 + v1) / 2
    total = ex * (1.0 / v[a] + 1.0 / v[b]) * dt

    def loss(E):
        return np.bincount(a, E, net.cells) + np.bincount(b, E, net.cells)

    limit = kernel.COURANT * vmin / dt
    if kind == "face":
        s = max(s, int(np.ceil(np.max((out + 0.5 * loss(ex)) / limit))))
    while True:
        share = theta_pair(total / s)
        raw = ex * (1 - share)
        amount = loss(raw)
        if kind == "stiff":
            # More weight on the end value only where the old difference
            # would drain a cell. Both cells use precisely the same flux.
            avail = np.maximum(0.0, s * limit - out)
            f = np.minimum(
                1.0, np.divide(avail, amount, out=np.ones_like(out), where=amount > 0)
            )
            share = 1.0 - (1.0 - share) * np.minimum(f[a], f[b])
            amount = loss(ex * (1 - share))
        frac = np.max((out + amount) / (s * limit))
        if frac < 1.0 + 1.0e-11:
            break
        assert kind == "exact"
        s += 1
        assert s <= kernel.MAX_SUBSTEPS
    ledger["max_share"] = max(ledger.get("max_share", 0.0), share.max())
    ledger["max_use"] = max(ledger.get("max_use", 0.0), frac)
    return s, share


def local(tr, tag):
    if tag in clock_table:
        return design(tr, tag)
    assert (
        tag in ("face", "exact", "stiff")
        and not tr.variance
        and getattr(tr, "reach_policy", None) is None
    )
    # Use the same trusted kernel and checks as timeclock. Keep coefficients
    # at a common channel-flow step, volumes symmetric around mid-step.
    z = design(tr, "icontrol")
    z.update(theta=tag)
    src = textwrap.dedent(inspect.getsource(kernel.Transport._advance))
    for a, b in [
        (
            "f = qf * flux_c if imp_diff else (qf * flux_c + ex *",
            "f = (qf * flux_c + (1.-weight)*ex *",
        ),
        (
            "_implicit_channel_diffusion(net, ex, c_after_adv, h,",
            "_implicit_channel_diffusion(net, weight*ex, c_after_adv, h,",
        ),
        (
            "self.substeps = max(self.substeps, s)",
            "s,weight=pair_clock(ledger,kind,net,ex,v0,v1,vmin,out_cell,w.dt,s)\n    assert s<=MAX_SUBSTEPS\n    ledger['steps']+=s\n    self.substeps = max(self.substeps, s)",
        ),
    ]:
        assert src.count(a) == 1
        src = src.replace(a, b)
    z["step"] = sha256(src.encode()).hexdigest()
    ctx = dict(vars(kernel), kind=tag, pair_clock=pair_clock, ledger=z)
    exec(compile(src, "<face-test>", "exec"), ctx)
    tr._advance = MethodType(ctx["_advance"], tr)
    return z


def trial(c, keys):
    work = SCR / ("pairtest-" + keys[0])
    work.mkdir(exist_ok=True)
    receipt = json.loads((HERE / (c + "-twotides-predictors.json")).read_bytes())
    with np.load(SCR / "twotides" / (c + "-weights.npz")) as f:
        med = f["medflow"]
    assert digest(list(med)) == receipt["shapes"]["medflow"]["digest"]
    methods = {k: (med if k.startswith("med") else med * 0) for k in keys}
    if c == sep.C:
        st = sep.archived()
    else:
        np.savez_compressed(work / (c + "-weights.npz"), **methods)
        pos = json.loads((HERE / (c + "-blind-map.json")).read_bytes())["points"]
    for key, v in methods.items():
        name = key.removeprefix("med").removeprefix("solo")
        z = []
        west = []
        native = sc.rt.qd.run

        def track(*args, **kw):
            tr = kw.get("start")
            if tr is None or not args[5] or (len(args[5]) != 43 and c != sep.C):
                return native(*args, **kw)
            if c == sep.C:
                z.append(local(tr, name))
                return native(*args, **kw)
            g = args[2]
            extra = [(k, g.channel_ids.index(ch), x) for k, ch, x in pos]
            z.append(local(tr, name))
            ix, y, rt, b = native(*args[:5], [*args[5], *extra], *args[6:], **kw)
            assert y.shape[1] == 47
            west.append(y[:, 43:].copy())
            return ix, y[:, :43], rt, b

        with patch.object(sc.rt.qd, "run", track):
            if c == sep.C:
                pred, r = sp.forecast(st, c, key, v)
                if name == "econtrol":
                    chk = "medflow" if key.startswith("med") else "cloudzero"
                    with np.load(sep.D / (chk + "-prediction.npz")) as u:
                        np.testing.assert_array_equal(pred, u["forecast"])
                np.savez_compressed(sep.D / (key + "-prediction.npz"), forecast=pred)
                save("september-" + key + "-forecast.json", r)
            else:
                with patch.object(sc, "SCR", work), chdir(HIST / c):
                    sc.run(c, key)
                with np.load(work / (c + "-" + key + ".npz")) as f:
                    assert len(west) == 1
                    np.savez_compressed(
                        SCR / (c + "-" + key + ".npz"),
                        t=f["t"],
                        y=f["y"],
                        western=west[0],
                    )
                    if name == "econtrol":
                        with np.load(SCR / (c + "-medflow.npz")) as p:
                            np.testing.assert_array_equal(p["y"], f["y"])
        assert len(z) == 1
        save(c + "-" + key + "-clock.json", z[0])


if __name__ == "__main__":
    if sys.argv[1] == "verify":
        r = np.r_[0.0, np.logspace(-15, 6, 400)]
        t = theta_pair(r)
        factor = (1.0 - (1.0 - t) * r) / (1.0 + t * r)
        assert np.max(abs(factor - np.exp(-r))) < 1e-13
        pd.DataFrame(dict(r=r, weight=t, computed=factor, analytic=np.exp(-r))).to_csv(
            HERE / "pair-clock.csv", index=False
        )
    else:
        trial(sys.argv[1], sys.argv[2:])
