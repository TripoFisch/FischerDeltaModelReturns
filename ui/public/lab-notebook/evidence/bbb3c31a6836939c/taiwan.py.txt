"""Wu and Dai (JHR 2020). Extract experimental parameters from Tables 1 and 2."""

import os, sys, hashlib, re
from pathlib import Path
from scipy.optimize import brentq
from scipy.stats import spearmanr
import pandas as pd
import numpy as np
from pypdf import PdfReader
import fdmr_py as f
from roma import R, G, T, H, sal
from similarity import HERE, sample, release

PAPER = "https://homepage.ntu.edu.tw/~hdai/papers.files/JHR2020.pdf"
SHA = "d72aebe2d8116bf67b1c3c44574ae2320fe107e6c8ed41099ec560e622e96a15"
FILE = Path(os.environ["SCR"]) / "jhr2020.pdf"


def recover():
    digest = hashlib.sha256(FILE.read_bytes()).hexdigest()
    assert digest == SHA
    pdf = PdfReader(FILE)
    source = {}
    target = {}
    for i in (4, 5, 6):
        for raw in pdf.pages[i].extract_text().splitlines():
            if not re.match(r"^[A-H][1-7] ", raw):
                continue
            e, *a = raw.replace("\u2212", "-").split()
            if len(a[0]) == 5:
                assert e not in source
                if e == "A1":
                    a[1] = "0"
                    a[4] = a[3]
                h, hu, rc, rl, ru, r0 = [float(x.split("+")[0]) for x in a[:6]]
                assert abs(h + hu - 1) < 1e-8 and r0 < ru <= rl
                d = h * rl + hu * ru
                source[e] = dict(
                    h=h,
                    lo=rl / r0 - 1,
                    up=ru / r0 - 1,
                    mean=d / r0 - 1,
                    nominal=rc / r0 - 1,
                )
            else:
                assert e not in target
                v, plus = map(float, a[2].split("+"))
                minus = float(a[3])
                F = float(a[-2].split("+")[0])
                assert plus >= 0 and minus <= 0
                target[e] = dict(
                    v=0.01 * v,
                    phi=float(a[0]),
                    ratio=float(a[1]),
                    vmin=0.01 * (v + minus),
                    vmax=0.01 * (v + plus),
                    F=F,
                )
    assert source.keys() == target.keys() and len(target) == 50
    return source, target


def prepare(mode, row):
    h = row["h"]
    if mode == "integrated":
        return release(sal(row["mean"]), -1)

    # Extended equation of state used only to supply the specified density.
    def eq(d):
        return brentq(lambda v: f.water_density_kg_m3(v, T) / R - 1 - d, 0.0, 310.0)

    x = eq(row["lo"])
    y = eq(row["up"])
    if mode == "horizontal":
        return [H * (1 - h), H * h], [y, x], [H * (1 - h), H * h], [0.0, 0.0]
    assert mode == "material"
    return [0.0, H * (1 - h), H * h], [0.0, y, x], [H, 0.0, 0.0], [0.0, y, x]


def score(src, observed):
    a = []
    for e, p in src.items():
        r = observed[e]
        u = (G * H * p["mean"]) ** 0.5
        # Potential head from the pressure integral over the initial column.
        pressure = p["up"] + (p["lo"] - p["up"]) * p["h"] ** 2
        # A complementary weight for dense liquid close to the bed.
        low = p["up"] + (p["lo"] - p["up"]) * (2 * p["h"] - p["h"] ** 2)
        for name, v in {
            "inviscid": u * 0.5,
            "empirical": u * 0.46,
            "pressure": 0.5 * (G * H * pressure) ** 0.5,
            "bed": 0.5 * (G * H * low) ** 0.5,
        }.items():
            a.append(
                dict(
                    case=e,
                    mode=name,
                    F_difference=r["v"] / u - r["F"],
                    density_ratio_diff=p["mean"] - p["nominal"],
                    v=v,
                    err=v - r["v"],
                    error_pct=100 * (v / r["v"] - 1),
                    range_ok=r["vmin"] <= v <= r["vmax"],
                )
            )
    return pd.DataFrame(a)


def run(scale, dx, modes, name):
    src, obs = recover()
    analytic = score(src, obs)
    print(analytic.groupby("mode").error_pct.agg(["min", "mean", "max"]))
    print(analytic[["density_ratio_diff", "F_difference"]].abs().max())
    analytic.to_csv(HERE / f"jhr-{name}-energy.csv", index=False)
    out = []
    for m in modes.split(","):
        for e, p in src.items():
            print(e, m, flush=True)
            state = prepare(m, p)
            ref = obs[e]
            a = sample(2.4, 0.964, dx, scale, state, p["mean"], 1 / 24.0, 6.0, ci=0.001)
            assert a.tip.max() < 2.4 - dx
            for cand in ("tip", "column", "thick", "tenth"):
                for t0, t1 in [(2.5, 6.0), (3.0, 5.0)]:
                    b = a[(a.t >= t0 - 1e-9) & (a.t <= t1 + 1e-9)]
                    speed, y = np.polyfit(b.t, b[cand], 1)
                    out.append(
                        dict(
                            case=e,
                            mode=m,
                            dx=dx,
                            scale=scale,
                            detector=cand,
                            start=t0,
                            speed=speed,
                            err=speed - ref["v"],
                            error_pct=100 * (speed / ref["v"] - 1),
                            in_range=ref["vmin"] <= speed <= ref["vmax"],
                            tip_m=float(b[cand].iloc[-1]),
                            water=a.water.max(),
                            salt=a.salt.max(),
                            gate=a.gate.iloc[-1],
                            extrapolated=max(state[1]) > 42,
                        )
                    )
    b = pd.DataFrame(out)
    if len(b) == 0:
        return
    assert np.isfinite(b.speed).all() and b.water.max() < 1e-7 and b.salt.max() < 1e-7
    b.to_csv(HERE / f"jhr-{name}.csv", index=False)
    for m, part in b.query("detector=='tip' and start==2.5").groupby("mode"):
        vals = part.speed.values
        x = np.array([obs[e]["v"] for e in part.case])
        print(
            m,
            len(x),
            np.mean(abs(vals - x)),
            np.mean(vals - x),
            part.in_range.sum(),
            spearmanr(vals, x).statistic,
        )


if __name__ == "__main__":
    if sys.argv[1] == "audit":
        x, y = recover()
        print(len(x), len(y), score(x, y).groupby("mode").error_pct.mean())
    else:
        run(float(sys.argv[1]), float(sys.argv[2]), *sys.argv[3:])
