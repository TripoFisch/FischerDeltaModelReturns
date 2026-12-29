"""Upstream uncertainty at a fixed forecast clock. Keep verification unchanged."""

from pairclock import (
    HERE,
    HIST,
    SCR,
    chdir,
    digest,
    json,
    local,
    np,
    patch,
    save,
    sc,
    sep,
    sys,
)

names = dict(central="halfclock", strong="twothirds", analytic="exact")


def replay(c, keys):
    work = SCR / ("sensitivity-" + keys[0])
    work.mkdir(exist_ok=True)
    receipt = json.loads((HERE / (c + "-twotides-predictors.json")).read_bytes())
    assert c != sep.C
    methods = {}
    codes = {}
    with np.load(SCR / "twotides" / (c + "-weights.npz")) as f:
        for key in keys:
            arm = next(k for k in names if key.startswith(k))
            label = key[len(arm) :]
            source = "medflow" if label == "ref" else "robust" + label
            assert digest(list(f[source])) == receipt["shapes"][source]["digest"]
            methods[key] = f[source]
            codes[key] = names[arm]
    np.savez_compressed(work / (c + "-weights.npz"), **methods)
    pos = json.loads((HERE / (c + "-blind-map.json")).read_bytes())["points"]
    for key, name in codes.items():
        z = []
        west = []
        native = sc.rt.qd.run

        def track(*args, **kw):
            tr = kw.get("start")
            if tr is None or len(args) < 6 or not args[5] or len(args[5]) != 43:
                return native(*args, **kw)
            g = args[2]
            extra = [(k, g.channel_ids.index(ch), x) for k, ch, x in pos]
            z.append(local(tr, name))
            ix, y, rt, b = native(*args[:5], [*args[5], *extra], *args[6:], **kw)
            assert y.shape[1] == 47
            west.append(y[:, 43:].copy())
            return ix, y[:, :43], rt, b

        with (
            patch.object(sc.rt.qd, "run", track),
            patch.object(sc, "SCR", work),
            chdir(HIST / c),
        ):
            sc.run(c, key)
        with np.load(work / (c + "-" + key + ".npz")) as f:
            assert len(west) == len(z) == 1
            if key.endswith("ref"):
                with np.load(SCR / (c + "-med" + name + ".npz")) as p:
                    np.testing.assert_array_equal(p["y"], f["y"])
                    np.testing.assert_array_equal(p["western"], west[0])
            np.savez_compressed(
                SCR / (c + "-" + key + ".npz"), t=f["t"], y=f["y"], western=west[0]
            )
        save(c + "-" + key + "-clock.json", z[0])


if __name__ == "__main__":
    replay(sys.argv[1], sys.argv[2:])
