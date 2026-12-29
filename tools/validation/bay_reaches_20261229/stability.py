"""Separate the wider point analysis from the incremental western contribution."""

from september import (
    C,
    D,
    HERE,
    SCR,
    archived,
    design,
    digest,
    end,
    grounds,
    invert,
    json,
    loc,
    np,
    operators,
    origin,
    patch,
    save as save,
    sys,
    warm,
)
from coupled import history
import regional, admit, passage
from carry_run import run
from beldon_check import screened, array

SHIFTS = "ref up low swap anti fast slow map".split()
EXTRA = "onlymud onlycyg onlysnc widecyg widesnc".split()


def readings(when, dur, station):
    p = D / f"{when}-{dur}.json"
    receipt = json.loads((HERE / "september-sensors.json").read_bytes())
    assert warm.sha(p) == receipt["files"][p.name]["digest"]
    prior = when == "prior"
    raw, z, meta = screened(
        json.loads(p.read_bytes()),
        origin,
        origin if prior else end,
        900 if dur == "E" else 3600,
        7 if prior else 0,
        station,
    )
    assert all(x.t <= (origin if prior else end) for x in raw)
    return raw, z, meta


def fields(st, base, signal, model, shifts):
    w, _, g, i, _, tr, clock, given, held = st[:9]
    u = g.net

    def cell(j, x):
        return u.first[j] + min(u.n[j] - 1, int(x / u.length[j] * u.n[j]))

    ground = np.array([cell(j, x) for _, j, x in given + held])
    options = {}
    proof = {}
    for name, f, k in [
        ("ref", 1, 0),
        ("up", 1.03, 0),
        ("low", 0.97, 0),
        ("swap", [0.97, 1.03], 0),
        ("anti", [1.03, 0.97], 0),
        ("fast", 1, -3),
        ("slow", 1, 3),
        ("map", 1, 0),
    ]:
        if name not in shifts:
            continue
        j = int(name == "map")
        extra = np.array([cell(g.channel_ids.index(ch), x) for _, ch, x in loc[j::2]])
        s = np.roll(signal * f, k, axis=0)
        if k < 0:
            s[k:] = np.nan
        if k > 0:
            s[:k] = np.nan
        obs = s - model[:, j::2]
        weeks = obs.reshape(7, -1, 2)
        daily = np.nanmean(weeks, axis=1)
        count = np.isfinite(weeks).sum(1)
        assert np.min(count) >= 24
        sign = np.sign(np.median(daily, axis=0))
        v = (np.sign(daily) == sign).all(0) * sign * np.min(abs(daily), axis=0)
        proof[name] = dict(
            signal=v.tolist(), counts=count.tolist(), daily=daily.tolist()
        )
        for which, on in [("mud", [1, 1]), ("snc", [1, 0]), ("cyg", [0, 1])]:
            if name != "ref" and which != "mud":
                continue
            mat = grounds(st, ground, extra, np.array(on, bool))
            local = np.array([mat @ v, mat.sum(1)])
            full = base + local * (1 - base[1])
            np.testing.assert_allclose(full[:, ground], base[:, ground], atol=1e-9)
            if name == "ref":
                options["only" + which] = local
            if which == "mud":
                options["least" + name] = full
            else:
                options["wide" + which] = full
    return options, proof


def make(c):
    if c == C:
        st = archived()
        book = json.loads((HERE / "september-launch.json").read_bytes())
        with np.load(D / "west.npz") as f:
            y, t = f["y"], f["t"]
            assert digest(y) == book["west"]
        signal = []
        rates = {}
        for site in ("SNC", "CYG"):
            _, z, rates[site] = readings("prior", "E", site)
            signal.append(array(z, t))
        signal = np.asarray(signal).T
        ids, ch, mask, r, _ = design(st, c)
        P, check = operators(st)
        base = np.array(
            invert(P, ids, mask, r["point"], len(st[5].c), check, "inverse")["inverse"]
        )
        opts, proof = fields(st, base, signal, y, SHIFTS)
        proof.update(prior=rates, operator=check)
        np.savez(SCR / (c + "-resist.npz"), controlcloud=base)
        opts.update(inverse=base, cloudzero=base * 0)

        def replay(tag):
            assert tag == c
            return st, book

        for module, group, keys in [
            (regional, "regional", ["anchormed", "fluxunbound", "fluxshort"]),
            (admit, "checkflow", ["capshort"]),
            (passage, "passage", ["floatfast", "floathalf", "pastfast", "pasthalf"]),
        ]:
            with (
                patch.object(regional, "history", replay),
                patch.object(admit, "history", replay),
            ):
                module.prepare(c)
            with np.load(SCR / group / (c + "-weights.npz")) as p:
                opts.update({key: p[key] for key in keys})
    else:
        st, _ = history(c)
        with np.load(SCR / f"{c}-antecedents.npz") as f:
            signal = f["E"]
        with np.load(SCR / f"{c}-mud-past.npz") as f:
            y = f["sample"]
        with np.load(SCR / (c + "-resist.npz")) as f:
            base = f["controlcloud"]
        opts, proof = fields(st, base, signal, y, ["ref"])
        with np.load(SCR / "safe" / (c + "-weights.npz")) as orig:
            np.testing.assert_array_equal(opts.pop("leastref"), orig["leastref"])
    admit.pack("stability", c, st, dict(index=np.array([], int)), opts, proof)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        make(sys.argv[1])
    else:
        run(sys.argv[1], sys.argv[2:], "stability")
