"""Rebuild (only) the western pre-issue correction with altered instrument inputs."""

from mud_ground import grounds, history, HERE, SCR, save, digest
import json, numpy as np, sys
from carry_run import run


def make(c):
    st, _ = history(c)
    w, _, g, i, _, tr, clock, given, held = st[:9]

    def cell(j, x):
        return g.net.first[j] + min(
            g.net.n[j] - 1, int(x / g.net.length[j] * g.net.n[j])
        )

    base = np.array([cell(j, x) for _, j, x in [*given, *held]])
    loc = json.loads((HERE / (c + "-mud-past.json")).read_bytes())
    with np.load(SCR / (c + "-resist.npz")) as a:
        unit = a["controlcloud"]
    with (
        np.load(SCR / (c + "-mud-past.npz")) as z,
        np.load(SCR / (c + "-antecedents.npz")) as b,
    ):
        np.testing.assert_array_equal(z["t"], clock[i - 2015 : i + 1])
        np.testing.assert_array_equal(b["t"], z["t"])
        y = z["sample"]
        assert digest(y) == loc["sample"]
        e = b["E"]
        assert (
            digest(e) == json.loads((HERE / "mud-antecedents.json").read_text())[c]["E"]
        )
    answer, proof = {}, {}
    for group, pos in enumerate(["agency", "card"]):
        points = loc["locations"][group::2]
        extra = np.array([cell(g.channel_ids.index(j), x) for k, j, x in points])
        assert all(pos in k for k, j, x in points) and not np.isin(extra, base).any()
        M = grounds(st, base, extra, np.array([True, True]))
        for tag, f, d in [
            ("ref", 1, 0),
            ("up", 1.03, 0),
            ("low", 0.97, 0),
            ("swap", [0.97, 1.03], 0),
            ("anti", [1.03, 0.97], 0),
            ("fast", 1, -3),
            ("slow", 1, 3),
        ]:
            if group and tag != "ref":
                continue
            series = np.roll(e * f, d, axis=0)
            if d > 0:
                series[:d] = np.nan
            if d < 0:
                series[d:] = np.nan
            r = series - y[:, group::2]
            daily = np.nanmean(r.reshape(7, -1, 2), axis=1)
            med = np.median(daily, axis=0)
            spread = np.median(np.abs(daily - med), axis=0)
            robust = (
                (np.sign(daily) == np.sign(med)).all(0)
                * np.sign(med)
                * np.maximum(0, abs(med) - spread)
            )
            update = unit + np.array([M @ robust, M.sum(1)]) * (1.0 - unit[1])
            np.testing.assert_allclose(update[:, base], unit[:, base], atol=1.0e-10)
            if tag == "ref" and not group:
                with np.load(SCR / "carry" / (c + "-weights.npz")) as b:
                    np.testing.assert_array_equal(update, b["joinmed"])
                continue
            key = "bias" + (tag if not group else "map")
            answer[key] = update
            proof[key] = dict(
                digest=digest(list(update)), signal=robust.tolist(), positions=points
            )
    path = SCR / "perturb"
    path.mkdir(exist_ok=True)
    np.savez_compressed(path / (c + "-weights.npz"), **answer)
    save(c + "-perturb-predictors.json", dict(shapes=proof))


if __name__ == "__main__":
    c = sys.argv[1]
    make(c)
    if len(sys.argv) > 2:
        run(c, sys.argv[2:], "perturb")
