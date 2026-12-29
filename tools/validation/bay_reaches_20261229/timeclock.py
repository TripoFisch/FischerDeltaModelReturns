"""Clock-only diagnostic. Use the pinned release step locally for each experiment.

The theta method evaluates one unique flux at each internal face. The
explicit share counts in the draining time. No observation enters the step.
"""

from replacement import (
    HERE,
    HIST,
    SCR,
    chdir,
    choices,
    deepcopy,
    history as history,
    json,
    np,
    package as package,
    pd,
    save,
    sc,
    sys,
)
from fdmr_plugins import transport as kernel
from hashlib import sha256
import textwrap, inspect
from pathlib import Path
from types import MethodType

clock_table = dict(
    econtrol=(0.0, False, 1),
    icontrol=(1.0, False, 1),
    aligned=(1.0, True, 1),
    edouble=(0.0, False, 2),
    idouble=(1.0, True, 2),
    halfclock=(0.5, False, 1),
    halfmatched=(0.5, True, 1),
    halffine=(0.5, True, 2),
    twothirds=(2.0 / 3.0, False, 1),
)


def design(tr, tag):
    theta, sync, factor = clock_table[tag]
    assert not tr.variance and getattr(tr, "reach_policy", None) is None
    path = Path(kernel.__file__)
    sig = sha256(path.read_bytes()).hexdigest()
    assert sig == "d897b5841c23f4107bc491239a9e43db73889c5451dd62d0d26e646f4b73b905"
    code = textwrap.dedent(inspect.getsource(kernel.Transport._advance))
    changes = {
        "np.zeros_like(ex) if imp_diff else ex": "ex if align else (1.-theta)*ex",
        "flux_c if imp_diff else (qf * flux_c + ex *": "flux_c if theta==1. else (qf * flux_c + (1.-theta)*ex *",
        "_implicit_channel_diffusion(net, ex, c_after_adv, h,": "_implicit_channel_diffusion(net, ex, c_after_adv, theta*h,",
        "self.substeps = max(self.substeps, s)": "s *= finer\n    assert s<=MAX_SUBSTEPS\n    ledger['steps']+=s\n    self.substeps = max(self.substeps, s)",
    }
    for a, b in changes.items():
        assert code.count(a) == 1, a
        code = code.replace(a, b)
    z = dict(
        steps=0,
        theta=theta,
        align=sync,
        factor=factor,
        release=sig,
        step=sha256(code.encode()).hexdigest(),
    )
    env = dict(vars(kernel), theta=theta, align=sync, finer=factor, ledger=z)
    exec(compile(code, "<diagnostic.step>", "exec"), env)
    tr.diffusion = "implicit" if theta > 0 else "explicit"
    tr._advance = MethodType(env["_advance"], tr)
    return z


def test(c, tags):
    rt = sc.rt
    rt.initialize = sc.research_start.initialize
    st, proof, stations, _ = rt.start(c)
    w, src, g, i, last, tr, clock = st[:7]
    pos = json.loads((HERE / (c + "-blind-map.json")).read_bytes())["points"]
    extra = [(k, g.channel_ids.index(ch), x) for k, ch, x in pos]
    base = tr.net.dispersion.copy()
    x = pd.read_csv(HERE / f"{c}-replacement.csv", float_precision="round_trip")
    lengths, volumes = choices(x)
    np.testing.assert_array_equal(base, lengths["unchangedd"])
    for tag in tags:
        v = deepcopy(tr)
        z = design(v, tag)
        np.testing.assert_allclose(v.mass(), tr.mass(), rtol=1.0e-12)
        low = np.inf

        def audit(k, q, *_):
            nonlocal low
            for a in (q.c, q.cn, q.cp):
                assert np.isfinite(a).all()
                low = min(low, a.min())

        rr, y, _, b = rt.qd.run(
            w, src, g, i, last, stations + extra, every=3, start=v, tally=audit
        )
        z.update(rt.validate(c, st, proof, rr, y, b, low))
        with np.load(rt.HERE / (c + "-margin.npz")) as p:
            np.testing.assert_array_equal(clock[rr], p["t"])
            if tag in ("econtrol", "icontrol"):
                key = {"econtrol": "unchangedd", "icontrol": "implicit"}[tag]
                with np.load(SCR / (c + "-" + key + ".npz")) as ref:
                    np.testing.assert_array_equal(y[:, :43], ref["y"])
                    np.testing.assert_array_equal(y[:, 43:], ref["western"])
            z["maximum"] = np.max(abs(y[:, :43] - p["y"]))
        save(c + "-" + tag + "-trial.json", z)
        np.savez_compressed(
            SCR / (c + "-" + tag + ".npz"), t=clock[rr], y=y[:, :43], western=y[:, 43:]
        )
        print(c, tag, z["maximum"], z["residual"], flush=True)


if __name__ == "__main__":
    c = sys.argv[1]
    with chdir(HIST / c):
        test(c, sys.argv[2:])
