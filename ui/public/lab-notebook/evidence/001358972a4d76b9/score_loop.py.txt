"""Score projected discharge even for cases stopped by the physical screen."""

from current import mt, auxiliary, data, json, np, HERE, SCR, CASES, csv_rows, digest
from meter_pair import compare


def loop():
    db = data()
    reports = []
    signs = []
    for c in CASES:
        inputs = json.loads((HERE / (c + "-current-check.json")).read_bytes())
        cases = {}
        for suffix in ("cycle", "soft"):
            proof = json.loads((HERE / (c + "-" + suffix + "-proof.json")).read_bytes())
            cases.update(proof["cases"])
        for i, (ch, site) in enumerate(mt.CHANNEL.items()):
            r = inputs[str(ch)]
            with np.load(SCR / f"{c}-current{ch}.npz") as f:
                clock = f["t"]
                targets = f["targets"]
                flow = {"solver": f["solver"]}
            for arm, d in cases.items():
                with np.load(SCR / f"{c}-{arm}-constraint.npz") as f:
                    np.testing.assert_allclose(
                        flow["solver"], f["before"][:, i], rtol=1e-8
                    )
                    flow[arm] = f["after"][:, i]
            with np.load(SCR / f"{c}-heldcycle.npz") as p:
                for k in p:
                    v = p[k]
                    assert (
                        digest(v)
                        == json.loads((HERE / (c + "-cycle-proof.json")).read_text())[
                            "loo"
                        ][k]
                    )
                    flow["omit" + k] = v[:, i]
                    delta = v[:, i] - flow["solver"]
                    signs.append(
                        dict(
                            case=c,
                            site=site,
                            arm=k,
                            peak_m3s=abs(delta).max(),
                            exchange_m3=150 * sum(abs(delta)),
                            rms_m3s=delta.std(),
                            share=delta.std() / flow["solver"].std(),
                        )
                    )
            for q in flow.values():
                assert abs(sum(q - flow["solver"]) * 300) < 1e-3
            auxiliary(
                c,
                site,
                targets,
                r,
                db[ch],
                {k: np.interp(targets, clock, q) for k, q in flow.items()},
                reports,
            )
    csv_rows("meter-score-cycle", reports)
    csv_rows("meter-transfer", signs)
    compare("cycle")


if __name__ == "__main__":
    loop()
