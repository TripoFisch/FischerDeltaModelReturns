"""Recreate both failed scalar solves, or verify their digests without compiling them."""
from hashlib import sha256
import json
from discovery_tank import SRC,fixed,read,np,simulate,sha,save


def precursors():
    root=SRC.read_text()
    at=root.index("    // Solve in head relative")
    end=root.index("        let residual = now.v",at)
    original="""    let (mut lo, mut hi) = (pond.0[0].z, pond.0.last().unwrap().z);
    let mut z = prior.z;
    for it in 1..=75 {
        let now = pond.level(z);
        let (a, u, l) = ports[0].flow(external[0] - z, old[0], dt);
        let (b, v, r) = ports[1].flow(external[1] - z, old[1], dt);
"""
    bracket=root[:at]+original+root[end:]
    origin=bracket.replace('''        // Static openings have an unbounded derivative at zero head.
        // Enforce geometric bracket contraction after 12 Newton attempts.
        z = if it <= 12 && trial > lo && trial < hi {''','''        z = if trial > lo && trial < hi {''').replace(
           'panic!("Storage iteration did not converge at z={} [{}, {}], H={:?}", z,lo,hi,external)',
           'panic!("Storage iteration did not converge at z={}", z)')
    for label,code in (("attempt",origin),("bracket",bracket)):
        assert sha256(code.encode()).hexdigest()==read("discovery-tank-"+label+".json")["source"]
        yield label,code


def flat():
    _,layout=fixed()
    t=np.arange(320)*900
    x=np.resize([4.76,4.76,4.75,4.77,4.7,4.76,4.76,4.76,4.76,4.76,4.8],len(t))
    p,d=simulate("synthetic",t,x,layout)
    checks=[v for r in d["checks"].values() for k,v in r.items() if k!="converged"]
    state=dict(n=len(p),series_ft=x[:11].tolist(),repeats=320,source=sha(SRC),
                 relative=max(v["relative"] for v in checks),
                 peak=max(v["residual_max_m3"] for v in checks))
    assert state==read("discovery-tank-flat.json")
    return state


if __name__=="__main__":
    print([k for k,v in precursors()])
    print(flat())
