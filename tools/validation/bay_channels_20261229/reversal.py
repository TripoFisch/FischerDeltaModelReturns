"""Drive mixing and drag with different velocity scales through reversal."""

from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import subprocess
import sys

import numpy as np
import pandas as pd
from memory_run import compile_code, work


def compile_treatments():
    compile_code()
    baseline = work / "time_response.cpp"
    text = baseline.read_text()

    def change(a, b):
        nonlocal text
        assert text.count(a) == 1
        text = text.replace(a, b)

    change("mode<=16", "mode<=19")
    assert text.count("mode==14") == 2
    text = text.replace("mode==14", "(mode==14||mode>=17)")
    change(
        "double eq=sqrt(G)*abs(q[j]/H)/C;",
        """// Velocity is the accepted state after the CFL check.
            double driver=(mode==17||mode==19)?velocity[j*k+k-1]:q[j]/H;
            double eq=sqrt(G)*abs(driver)/C;""",
    )
    change(
        "double botk=z<k-1?nu[z+1]:2*base;",
        """double botk=z<k-1?nu[z+1]:2*base;
             // u_old chooses the nonnegative drag coefficient. The implicit
             // solve chooses the signed bottom velocity in the new tide.
             // With the layer thickness hx the sink is Cd*|u_old|*u_new/hx.
             if(z==k-1 && (mode==18||mode==19))
               botk=hx*G*abs(velocity[a])/square(C);""",
    )
    out = work / "reversal.cpp"
    out.write_text(text)
    meta = json.loads(open("memory-build.json").read())
    args = meta["flags"] + [str(out), "-o", str(work / "momentum.so")]
    subprocess.run(args, check=True)
    meta["reversal"] = hashlib.sha256(out.read_bytes()).hexdigest()
    with open("reversal-build.json", "w") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")


def run(workers):
    prior = pd.read_csv("memory-measured.csv")
    control = prior[prior.arm.isin([6, 10, 14])]
    assert len(control) == 210
    compile_treatments()
    import momentum as m

    _, tests = m.dataset()
    one = next(r for r in tests.itertuples() if r.case == 4)
    for grid in (250, 500):
        for arm in (6, 10, 14):
            old = control.query("case == 4 and arm == @arm and grid == @grid").iloc[0]
            sim = m.solve(one, grid, 8, arm)
            for key in ("xmin", "xmax", "cycles", "incoming", "outgoing", "counter"):
                np.testing.assert_allclose(sim[key], old[key], rtol=1e-10, atol=1e-9)
    arms = (17, 18, 19)
    checks = []
    for arm in arms:
        fresh = m.solve(one, 500, 8, arm, sea=0.)
        assert fresh["highest"] == 0
        neutral = m.solve(one, 500, 8, arm, contrast=0.)
        checks.append(dict(arm=arm, fresh=fresh["highest"], neutral=neutral["xmax"],
                           neutral_mass=neutral["residual"]))
    pd.DataFrame(checks).to_csv("reversal-limits.csv", index=False)

    def evaluate(job):
        r, grid, arm = job
        try:
            return dict(m.solve(r, grid, 8, arm), failure="")
        except AssertionError as e:
            return dict(case=r.case, grid=grid, arm=arm, stable=False,
                        failure=str(e) or "solver limit")

    jobs = [(r, g, a) for g in (500, 250) for r in tests.itertuples() for a in arms]
    rows = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for j, row in enumerate(pool.map(evaluate, jobs)):
            rows.append(row)
            if (j+1) % 15 == 0:
                print(j+1, flush=True)
    data = pd.DataFrame(rows).sort_values(["grid", "case", "arm"])
    assert len(data) == 210
    data.to_csv("reversal-measured.csv", index=False, float_format="%.12g")
    records = []
    for (g, arm), group in data.groupby(["grid", "arm"]):
        frame = group.set_index("case")
        v = dict(grid=g, arm=arm, failed=(frame.failure != "").sum(),
                 settled=frame.stable.sum(), residual=frame.residual.abs().max(),
                 volume=frame.qerr.abs().max(), lowest=frame.lowest.min(),
                 highest=frame.highest.max(), cfl=frame.cfl.max())
        for key in ("dmax", "dmin", "swing"):
            x = frame[key].abs() / 1000
            v[key] = x.mean()
            v[key+"_n"] = x.count()
            for a in (6, 14):
                ref = control.query("grid == @g and arm == @a").set_index("case")
                score = ref[key].abs() / 1000
                v[key+"_wins_"+str(a)] = (x < score-1e-9).sum()
        records.append(v)
    pd.DataFrame(records).to_csv("reversal-overview.csv", index=False, float_format="%.12g")


if __name__ == "__main__":
    run(int(sys.argv[1]))
