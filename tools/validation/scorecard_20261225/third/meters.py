"""Estimate a current-meter bin from the local velocity and its trailing tendency."""

import kills
import numpy as np
from october import DIR, gain, source
from support import save, stats


def run():
    coeff = {}
    out = {}
    for name, opts in (
        ("fit", {"early": True}),
        (
            "oct",
            {
                "early": False,
                "window": ("2026-10-08", "2026-10-24"),
                "source": source,
                "current_dir": DIR,
            },
        ),
        ("dec", {"early": False}),
    ):
        result = out[name] = {}
        for sid, d in kills.sample(**opts).items():
            v = np.array(d["rows"])[:, 3]
            x = v[576:]
            y = d["obs"][576:]
            # Last half-hour change captures phase at the local bin. The
            # modeled section discharge itself remains unchanged.
            dx = x - v[570:-6]
            ok = np.isfinite(x + y + dx)
            design = np.column_stack([np.maximum(x, 0), np.minimum(x, 0), dx])
            if name == "fit":
                w = np.linalg.lstsq(design[ok], y[ok], rcond=None)[0]
                coeff[sid] = (gain(x, y), w)
            (a, b), w = coeff[sid]

            def score(z, y=y, ok=ok):
                valid = ok & (np.abs(y) >= 0.05)
                return dict(
                    stats(y[ok], z[ok]),
                    reversed=int(np.sum((y * z < 0) & ok)),
                    above_5cms=int(valid.sum()),
                    reversed_above_5cms=int(np.sum((y * z < 0) & valid)),
                    signed_r=np.corrcoef(y[ok], z[ok])[0, 1],
                )

            r = result[sid] = {
                "weights": w,
                "baseline": score(np.where(x >= 0, a, b) * x),
                "local": score(design @ w),
            }
            print(
                name,
                sid,
                [
                    (
                        round(r[k]["rmse"] * 100, 2),
                        r[k]["reversed"],
                        r[k]["reversed_above_5cms"],
                    )
                    for k in ("baseline", "local")
                ],
                flush=True,
            )
    save("meters", out)


if __name__ == "__main__":
    run()
