"""Prepare isolated source for step-failure logging and conservative refinement."""

from pathlib import Path
import shutil
import hashlib


def build(src, dst):
    dst.mkdir(parents=True, exist_ok=False)
    for f in ("Cargo.toml", "Cargo.lock"):
        shutil.copyfile(src / f, dst / f)
    shutil.copytree(src / "crates", dst / "crates")
    p = dst / "crates/fdmr-math/src/saint_venant/mod.rs"
    assert (
        hashlib.sha256(p.read_bytes()).hexdigest()
        == "27ebf0323a43906f8edfb1ec05aaf36ff4114278d61f946b26900062443b28c9"
    )
    old = p.read_text()
    j = old.index("    pub fn step_adaptive_fast_observed(")
    k = old.index("        match self.step_fast(", j)
    edit = """        let max_dt = std::env::var("DELTA_RESEARCH_STEP")
            .map_or(f64::INFINITY, |v| v.parse::<f64>().unwrap());
        if dt > max_dt && halvings > 0 {
            let mid = Forcing::between(before, after, 0.5);
            let (a,b)=self.step_adaptive_fast_observed(state,ws,dt/2.0,before,&mid,set,
                halvings-1,max_dz,threads,accepted)?;
            let (c,d)=self.step_adaptive_fast_observed(state,ws,dt/2.0,&mid,after,set,
                halvings-1,max_dz,threads,accepted)?;
            return Ok((a+c,b+d));
        }
"""
    tail = old[k:].replace(
        "            Err(_) => {",
        """            Err(failure) => {
                eprintln!("retry {dt} {failure:?}");""",
        1,
    )
    assert "retry {dt}" in tail
    p.write_text(old[:k] + edit + tail)


if __name__ == "__main__":
    build(Path("src"), Path("build/clock"))
