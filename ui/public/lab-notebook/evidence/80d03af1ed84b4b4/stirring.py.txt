"""Timing of velocity-driven mixing in a repeating physical tide.

Use the previous complete cycle for amplitude ratios and harmonic phase.
Rebuild the same disposable compiled extension as reversal.py.
"""

from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import subprocess
import sys

import numpy as np
import pandas as pd
from memory_run import compile_code, work

DRIVE = r"""
            const int b = j*k+k-1;
            const int hidx = i*(n+1)+j;
            double bulk=q[j]/H;
            double proxy=velocity[b];
            if(mode==21){
              double ke=0;
              for(int z=0;z<k;z++) ke+=ds*square(velocity[j*k+z]);
              proxy=sqrt(ke);
            }
            double tfrac=step/dt;
            // Multiple accepted substeps must sum to one sample.
            sample[hidx]+=bulk*tfrac;
            sumBulk[j]+=square(bulk)*tfrac;
            sumNear[j]+=square(proxy)*tfrac;
            if(mode==22){
              cosU[j]+=bulk*co[i]*tfrac;
              sinU[j]+=bulk*si[i]*tfrac;
              cosB[j]+=proxy*co[i]*tfrac;
              sinB[j]+=proxy*si[i]*tfrac;
            }
            double driver=bulk;
            if(l>0 && mode==22 && valid[j]){
              // Delay is positive if the lower velocity peaks later.
              double it=fmod(i-delay[j]+2.*ns, double(ns));
              int il=int(it), ir=(il+1)%ns;
              double rem=it-il;
              driver=(1.-rem)*past[il*(n+1)+j]+rem*past[ir*(n+1)+j];
            }
            if(l>0 && (mode==20||mode==21) && valid[j])
              driver=proxy*ratio[j];
            double eq=sqrt(G)*abs(driver)/C;
"""

UPDATE = r"""
    for(int j=0;j<=n;j++){
      if(mode==22){
        valid[j]=hypot(cosU[j],sinU[j])>1.e-10 && hypot(cosB[j],sinB[j])>1.e-10;
        if(valid[j]){
          // arg(B * conj(U)) gives the shortest signed circular delay.
          delay[j]=atan2(sinB[j]*cosU[j]-cosB[j]*sinU[j],
                         cosB[j]*cosU[j]+sinB[j]*sinU[j])*ns/pi2;
        }
      }else{
        valid[j]=sumNear[j]>1.e-14;
        if(valid[j])ratio[j]=sqrt(sumBulk[j]/sumNear[j]);
      }
    }
    past.swap(sample);
"""

STATE = r"""
  const double pi2=2.*acos(-1.);
  vector<double> ratio(n+1,1.),delay(n+1),past(ns*(n+1)),co(ns),si(ns);
  vector<int> valid(n+1);
  for(int i=0;i<ns;i++){
    co[i]=cos(pi2*i/ns);
    si[i]=sin(pi2*i/ns);
  }
"""


def compile_treatments():
    compile_code()
    text = (work / "time_response.cpp").read_text()

    def change(a, b):
        nonlocal text
        assert text.count(a) == 1
        text = text.replace(a, b)

    change("mode<=16", "mode<=22")
    assert text.count("mode==14") == 2
    text = text.replace("mode==14", "(mode==14||mode>=20)")
    change("  int substeps=0;", "  int substeps=0;" + STATE)
    change("    old=c;", """    old=c;
    vector<double> sumNear(n+1),sumBulk(n+1),sample(ns*(n+1));
    vector<double> cosU(n+1),sinU(n+1),cosB(n+1),sinB(n+1);""")
    change("double eq=sqrt(G)*abs(q[j]/H)/C;", DRIVE)
    change("    double err=0,change=-mass0;", UPDATE+"    double err=0,change=-mass0;")
    out = work / "stirring.cpp"
    out.write_text(text)
    with open("memory-build.json") as f:
        meta = json.load(f)
    args = meta["flags"] + [str(out), "-o", str(work / "momentum.so")]
    subprocess.run(args, check=True)
    meta["stirring"] = hashlib.sha256(out.read_bytes()).hexdigest()
    with open("stirring-build.json", "w") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")


def test_timing():
    n = 360
    t = np.arange(n)
    ref = np.sin(2*np.pi*t/n)
    for k in (-30, 0, 15, 90):
        bed = 0.2*np.roll(ref, k)
        scale = np.linalg.norm(ref) / np.linalg.norm(bed)
        c, s = np.cos(2*np.pi*t/n), np.sin(2*np.pi*t/n)
        delay = np.angle(complex(c@bed, s@bed)*complex(c@ref, -s@ref))*n/(2*np.pi)
        assert abs(delay-k) < 1.e-9
        np.testing.assert_allclose(np.roll(ref, round(delay)), scale*bed, atol=1.e-14)



def run(workers):
    test_timing()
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
    arms = (20, 21, 22)
    checks = []
    for arm in arms:
        fresh = m.solve(one, 500, 8, arm, sea=0.)
        assert fresh["highest"] == 0
        neutral = m.solve(one, 500, 8, arm, contrast=0.)
        checks.append(dict(arm=arm, fresh=fresh["highest"], neutral=neutral["xmax"],
                           neutral_mass=neutral["residual"]))
    pd.DataFrame(checks).to_csv("stirring-limits.csv", index=False)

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
    data.to_csv("stirring-measured.csv", index=False, float_format="%.12g")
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
    pd.DataFrame(records).to_csv("stirring-overview.csv", index=False, float_format="%.12g")


if __name__ == "__main__":
    run(int(sys.argv[1]))
