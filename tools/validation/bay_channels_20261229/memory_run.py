"""Rerun eight-layer Delft tests with three turbulence responses.

Copy momentum.cpp.txt as momentum.cpp together with rigter.py, momentum.py
and departure_build.py from bay_reaches_20261229 into a disposable folder.
Set SCR to a scratch folder with the 105 water archives and the paper.
"""

import hashlib, json, os, subprocess, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import departure_build
import pandas as pd

work = Path(os.environ["SCR"])


def compile_code():
    build = departure_build.build()
    src = (work / "convective.cpp").read_text()

    def replace(a, b):
        nonlocal src
        assert src.count(a) == 1, a
        src = src.replace(a, b)

    replace("mode<=13", "mode<=16")
    replace(
        "vector<double> integral(N+k);",
        "vector<double> integral(N+k), memory(N+k,1.), next_memory(N+k,1.);",
    )
    replace(
        "double Ri=max(0.,strat)/(square(shear)+1e-10);",
        """
               // A single strongly stratified interface can protect its
               // immediate neighbors against turbulent overturning.
               if(mode==16){
                 int lo=max(1,z-1), hi=min(k-1,z+1);
                 for(int b=lo;b<=hi;b++)
                   strat=max(strat,G*d*.5*(right[b]-right[b-1]+left[b]-left[b-1])/hx);
               }
               // A layer still has turbulent kinetic energy at resolved slack.
               double Ri=max(0.,strat)/(square(shear)+1e-10+(mode==15?square(vm*distortion/hx):0.));""",
    )
    replace(
        "double f=1/(1+5*Ri);",
        """double f=1/(1+5*Ri);
               // Commit the limiter only after a successful CFL check. A
               // rejected trial must not age the turbulence state.
               if(mode==14){
                 double rate=max(vm*distortion/hx,0.);
                 next_memory[a]=f+(memory[a]-f)*exp(-rate*trial);
                 f=next_memory[a];
               }""",
    )
    replace(
        "velocity.swap(candidate);",
        "velocity.swap(candidate); if(mode==14)memory.swap(next_memory);",
    )
    out = work / "time_response.cpp"
    out.write_text(src)
    subprocess.run(
        build["flags"] + [str(out), "-o", str(work / "momentum.so")], check=True
    )
    build["study"] = hashlib.sha256(out.read_bytes()).hexdigest()
    Path("memory-build.json").write_text(json.dumps(build, indent=2) + "\n")


def run(workers):
    compile_code()
    import momentum as m

    raw, tests = m.dataset()
    arms = [6, 10, 14, 15, 16]
    controls = []
    for arm in arms:
        r = next(v for v in tests.itertuples() if v.case == 4)
        zero = m.solve(r, 500, 8, arm, sea=0.0)
        neutral = m.solve(r, 500, 8, arm, contrast=0.0)
        assert zero["highest"] == 0
        controls.append(
            dict(
                arm=arm,
                fresh=zero["highest"],
                neutral=neutral["xmax"],
                neutral_mass=neutral["residual"],
            )
        )
    pd.DataFrame(controls).to_csv("memory-limits.csv", index=False)

    def task(pair):
        row, arm = pair
        try:
            return dict(m.solve(row, grid, 8, arm), failure="")
        except AssertionError as e:
            return dict(
                case=row.case,
                grid=grid,
                arm=arm,
                failure=str(e) or "solver check",
                stable=False,
            )

    blocks = []
    for grid in (500, 250):
        with ThreadPoolExecutor(max_workers=workers) as ex:
            jobs = [(r, a) for r in tests.itertuples() for a in arms]
            results = []
            for i, row in enumerate(ex.map(task, jobs)):
                results.append(row)
                if (i + 1) % 25 == 0:
                    print(grid, i + 1, len(jobs), flush=True)
        v = pd.DataFrame(results).sort_values(["case", "arm"])
        assert not v[v.arm.isin([6, 10])].failure.any()
        assert len(v) == 175
        blocks.append(v)
        pd.concat(blocks).to_csv(
            "memory-measured.csv", index=False, float_format="%.12g"
        )
    report = []
    for b in blocks:
        ref = b[b.arm == 6].set_index("case")
        for arm, s in b.groupby("arm"):
            a = s.set_index("case")
            row = dict(
                grid=int(a.grid.iloc[0]),
                arm=arm,
                failed=int((a.failure != "").sum()),
                settled=int(a.stable.sum()),
                salt=a.residual.abs().max(),
                volume=a.qerr.abs().max(),
                cfl=a.cfl.max(),
                minimum=a.lowest.min(),
                maximum=a.highest.max(),
            )
            for k in ("dmin", "dmax", "swing"):
                x = a[k].abs() / 1000
                y = ref[k].abs() / 1000
                row.update(
                    {
                        k: x.mean(),
                        k + "_n": x.count(),
                        k + "_wins": int((x < y - 1e-9).sum()),
                        k + "_worst_change": (x - y).max(),
                    }
                )
            report.append(row)
    tab = pd.DataFrame(report)
    tab.to_csv("memory-aggregate.csv", index=False, float_format="%.12g")
    print(
        tab[
            ["grid", "arm", "failed", "settled", "dmin", "dmax", "swing", "swing_wins"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    run(int(sys.argv[1]))
