"""Use the own-water solver for paired marsh tests with unedited forcing.

Keep the cold cache in a private case directory. Existing station/operation
files are read-only. Fixed tables, geometry and fork time series are saved
for each arm, with the entire water solver operating at its ordinary settings.
"""

from contextlib import chdir
from unittest.mock import patch
from pathlib import Path
import hashlib, json, os, sys
import numpy as np
import breach, fixed_ports
from fdmr_plugins.dsm2 import operate
from sherman import CHANNELS, SCR, HERE, save

TR = Path(os.environ["TR"])
HOME = Path(os.environ["RESEARCH"])
HIST = HOME / "hypothesis"
WET = {"reed": (301,), "bothreed": (296, 301)}
NUMS = CHANNELS + (284, 300, 51, 52, 53, 435, 436, 309, 310, 106, 144, 430, 495)


def edit(net, h, arm):
    proof = {}
    if arm in WET:
        # Screen n=0.08, already present in the network. It is an upper
        # resistance scenario, not a site coefficient inferred from imagery.
        assert 0.08 in [s[3] for s in net.channels]
        for key in WET[arm]:
            i = net.channel_ids.index(key)
            u, v, l, r, s = net.channels[i]
            assert r == 0.033
            net.channels[i] = u, v, l, 0.08, s
            proof[key] = {"was": r, "now": 0.08}
    elif arm != "original":
        raise ValueError(arm)
    return proof


def package(case):
    return Path(os.environ["POOL"]) / (
        "nov19-frozen" if case == "nov19" else "frozen-20261204"
    )


def history(case):
    with chdir(HIST / case):
        return load(case)


load = breach.frozen


def run(case, arm, modifier=edit):
    name = case + "-" + arm
    scratch = SCR / case
    scratch.mkdir(exist_ok=True)
    evidence = {}
    raw = operate.solver
    steps = []

    def observe(*a, **kw):
        class Monitor:
            def __init__(self, sv):
                self.sv = sv

            def __getattr__(self, k):
                return getattr(self.sv, k)

            def step(self, params, inflow):
                sig = hashlib.sha256(repr((params, inflow)).encode()).hexdigest()
                n = self.sv.step(params, inflow)
                steps.append((sig, n))
                return n

        return Monitor(raw(*a, **kw))

    def change(net, h, mode):
        assert mode == arm
        p = net.pool_names.index("liberty")
        evidence["geometry"] = modifier(net, h, arm)
        return dict(mode=arm, ports=[{"column": net.pool_columns[p][0]}])

    def review(st, w, y, labels):
        original, _, g, i, end = st[:5]
        face = [g.channel_ids.index(n) for n in NUMS]
        volume = w.volume[i : end + 1, face].astype(float)
        flux = w.flow[i + 1 : end + 1, face].astype(float)
        d = np.diff(volume, axis=0) - g.dt * (flux[:, :, 0] - flux[:, :, 1])
        balance = np.abs(d).sum() / (np.abs(flux).sum() * g.dt)
        assert np.isfinite(flux).all() and volume.min() > 0 and balance < 1e-5
        initial = w.volume[0, face].astype(float)
        before = original.volume[0, face].astype(float)
        hashes, count = map(np.asarray, zip(*steps, strict=True))
        assert len(steps) == end
        evidence.update(
            steps=len(steps),
            split=int((count > 1).sum()),
            balance=balance,
            peak_residual_m3=abs(d).max(),
            first_delta_m3=(initial - before).sum(),
            initial_m3=initial.sum(),
            earlier_m3=before.sum(),
        )
        if arm == "original":
            for key in ("volume", "flow", "opening_flow", "pool_volume"):
                np.testing.assert_array_equal(getattr(w, key), getattr(original, key))
            with np.load(TR / (case + "-margin.npz")) as z:
                error = float(abs(y - z["y"]).max())
                evidence["salt_identity"] = error
                assert error <= 1e-5
        else:
            with np.load(SCR / (case + "-original-water.npz")) as z:
                evidence.update(
                    setting_diff=int((hashes != z["settings"]).sum()),
                    step_diff=int((count != z["count"]).sum()),
                )
        np.savez_compressed(
            SCR / (name + "-water.npz"),
            settings=hashes,
            count=count,
            initial=initial,
            flux=flux,
            volume=volume,
            time=st[6][i + 1 : end + 1],
            keys=NUMS,
        )

        def mean(ch, s):
            return float(flux[:, NUMS.index(ch), s].mean())

        evidence["mean_flow_m3_s"] = {
            "upper_east": mean(281, 0),
            "southern": mean(283, 1) + mean(299, 1),
            "transfer": mean(295, 1),
            "broad": mean(285, 1),
            "threemile": -mean(310, 0),
        }
        evidence["absolute_flow_m3_s"] = {
            ch: float(abs(flux[:, NUMS.index(ch), 1]).mean()) for ch in CHANNELS
        }
        evidence["daily_store_m3"] = {
            ch: float(
                abs(np.diff(volume[:, NUMS.index(ch)])).sum() / 2 * 288 / len(flux)
            )
            for ch in CHANNELS
        }

    with (
        chdir(scratch),
        patch.object(breach, "HERE", SCR),
        patch.object(breach, "frozen", history),
        patch.object(fixed_ports, "apply", change),
        patch.object(operate, "solver", observe),
    ):
        breach.run(package(case), case, arm, review)
    info = json.loads((SCR / (name + ".json")).read_text())
    evidence.update(
        {
            k: info[k]
            for k in (
                "minimum",
                "residual",
                "budget",
                "warm",
                "package",
                "own_water_sha256",
                "region_sha256",
                "observation_store_sha256",
            )
        }
    )
    if arm != "original":
        ref = json.loads((SCR / (case + "-original.json")).read_text())
        for k in ("region_sha256", "observation_store_sha256", "package"):
            assert info[k] == ref[k]
    save(name + "-hydro.json", evidence)
    print(
        name,
        evidence["mean_flow_m3_s"],
        evidence.get("setting_diff"),
        evidence.get("step_diff"),
        flush=True,
    )


if __name__ == "__main__":
    for key in sys.argv[2:]:
        run(sys.argv[1], key)
