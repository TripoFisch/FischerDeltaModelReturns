"""Private second build for nonlinear iteration and legacy constraint experiments."""
from difflib import unified_diff
from pathlib import Path
from unittest.mock import patch
import inspect
import os
import subprocess

import adaptive_build as first
from marsh import HERE,MC,save,sha

BASE=MC/"step/newton"
SOURCE=BASE/"source"
ROW=Path(os.environ["HY"])/"valve_row.rs"
ROW_DRIVER=ROW.with_name("valve_source.py")

# The old benchmark implementation is included verbatim in this copy only.
def previous(code):
    mark="            let into = if q == 0.0 { dh > 0.0 } else { q > 0.0 };"
    value=ROW_DRIVER.read_text().split('    use = """')[1].split('"""')[0]
    assert "DELTA_RESEARCH_VALVE" in value and "valve_row(q,dh,s,c,&method)" in value
    return first.edit(code,mark,value+mark)+"\n"+ROW.read_text()


def changes(name,code):
    out=first.changes(name,code)
    if name==first.BINDING:
        out=first.edit(out,"""        let mut taken = 0;
        for (a, b, step, remaining) in intervals {""",
            """        let mut taken = 0;
        let mut cost = 0;
        for (a, b, step, remaining) in intervals {""")
        out=first.edit(out,"let (count, _) = net","let (count, iterations) = net")
        return first.edit(out,"""        taken += count;
        }
        if taken > 1 {""","""        taken += count;
        cost += iterations;
        }
        eprintln!("N197_END {} {} {}", i+1, taken, cost);
        if taken > 1 {""")
    out=previous(out)
    before="""        for iteration in 1..=set.max_iterations {
            if threads > 1 && n_chan >= 16 {"""
    setup="""        // Private trace. Node and element indices refer to the
        // monitored free one-way opening, never to the damping law.
        let mz_node = std::env::var("MZ_NODE").ok().and_then(|s|s.parse::<usize>().ok());
        let mz_pool = std::env::var("MZ_POOL").ok().and_then(|s|s.parse::<usize>().ok());
        let mz_policy = std::env::var("MZ_POLICY").unwrap_or_default();
        let mut mz_prev = vec![0.0; if mz_policy=="aitken" {self.nodes} else {0}];
        let mut mz_huge = usize::MAX;
        let mut mz_alpha = 1.0;

"""
    out=first.edit(out,before,setup+before)
    old="""            let damped = max_dz > 0.0 && raw_dz > max_dz;
            let alpha = if damped { max_dz / raw_dz } else { 1.0 };"""
    new="""            let mut damped = max_dz > 0.0 && raw_dz > max_dz;
            let mut alpha = if damped { max_dz / raw_dz } else { 1.0 };
            // No change to the residual, the old state or the convergence
            // thresholds. Only full, unmodified steps can be accepted.
            if iteration >= 8 && !mz_policy.is_empty() {
                let mut j = 0;
                for n in 1..self.nodes {
                    if ws.node_rhs[at(n)].abs() > ws.node_rhs[at(j)].abs() {j=n;}
                }
                let cj = ws.node_rhs[at(j)];
                if iteration > 8 && cj.abs() > set.tolerance {
                    let mut relax: f64 = match mz_policy.as_str() {
                        "half" => 0.5,
                        "late" if iteration > 16 => 0.5,
                        "quarter" => 0.25,
                        _ => 1.0,
                    };
                    if mz_policy=="aitken" && mz_huge==j && cj*mz_prev[j]<0.0
                        && cj.abs() >= mz_prev[j].abs() {
                        let mut dot = 0.0;
                        let mut sq = 0.0;
                        for n in 0..self.nodes {
                            let dif = ws.node_rhs[at(n)]-mz_prev[n];
                            dot += dif*mz_prev[n];
                            sq += dif*dif;
                        }
                        if sq>0.0 {relax=(-mz_alpha*dot/sq).clamp(0.1,1.0);}
                    }
                    if relax < 1.0 { alpha=alpha.min(relax); damped=true; }
                }
                if mz_policy=="aitken" {
                    for n in 0..self.nodes { mz_prev[n]=ws.node_rhs[at(n)]; }
                    mz_huge=j;
                    mz_alpha=alpha;
                }
            }
            if let (Some(n),Some(p)) = (mz_node,mz_pool) {
                if iteration >= 8 {
                    let h = state.node_z[n] - state.elements[p][0];
                    let q = state.elements[p][1];
                    let dh = ws.node_rhs[at(n)] - ws.node_rhs[at(self.offset[p])];
                    let dq = ws.node_rhs[at(self.offset[p]+1)];
                    eprintln!("N197_ROW {} {} {} {} {} {} {} {} {}", iteration, dt,
                        alpha, state.node_z[n], h, q, ws.node_rhs[at(n)], dh, dq);
                }
            }"""
    out=first.edit(out,old,new)
    tail="            if !damped && dz_max < set.tolerance && dq_max < set.tolerance * q_max {"
    note="""            if mz_node.is_some() && iteration >= 8 {
                eprintln!("N197_RES {} {} {} {:?} {:?}", dz_max, dq_max, q_max, big_z.1, big_q.1);
            }
"""
    return first.edit(out,tail,note+tail)


def main():
    # Reuse the exact isolation, digest and offline build safeguards.
    source=inspect.getsource(first.build)
    issue=source.replace("adaptive-step-private.txt","node-197-private.txt").replace(
                      "adaptive-step-build.json","node-197-build.json")
    assert "adaptive-step-" not in issue
    local=dict(vars(first),MC=MC/"step",BASE=BASE,SRC=SOURCE,LIB=BASE/"lib",changes=changes)
    exec(compile(issue,"<newton-private>", "exec"),local)
    local["build"]()
    job=["cargo","test","--offline","--frozen","--release","--jobs","1","-p","fdmr-math",
         "--lib","valve_sign_roots_and_gradient"]
    env=dict(os.environ,CARGO_TARGET_DIR=str(BASE/"target"),CARGO_NET_OFFLINE="true")
    output=subprocess.check_output(job,cwd=SOURCE,env=env,text=True,timeout=500)
    assert "1 passed" in output
    save("node-197-valve-test.json",dict(command=job,source=sha(ROW),
         driver=sha(ROW_DRIVER),private=sha(HERE/"node-197-private.txt"),test=output.splitlines()))


if __name__=="__main__":main()
