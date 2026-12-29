"""Disposable parallel-storage closure for the predeclared marsh trials.

Both solver paths retain full continuity width. The active strips share
the full-depth channel's hydraulic radius. Area, conveyance and their
derivatives therefore scale together only in the momentum equation.
This idealization ignores lateral momentum carried by storage exchange.
"""

from pathlib import Path
import os
from unittest.mock import patch
import valve_source

TARGET = Path(os.environ["SCR"]) / "split"
MOD = "crates/fdmr-math/src/saint_venant/mod.rs"
METHOD = """
// Applied consistently at both times. The setting is immutable within
// a process, indexed by the ordered channels in the expanded grid.
fn active_strip(ci: usize) -> f64 {
    static FRACTIONS: std::sync::OnceLock<Vec<f64>> = std::sync::OnceLock::new();
    let factors = FRACTIONS.get_or_init(|| {
        if let Ok(s) = std::env::var("SHERMAN_ACTIVE_WIDTH") {
            s.split(',').map(|v| {
                let f = v.parse::<f64>().unwrap();
                assert!(f > 0. && f <= 1.);
                f
            }).collect()
        } else { Vec::new() }
    });
    factors.get(ci).copied().unwrap_or(1.0)
}

fn strip(h: Hyd, f: f64) -> Hyd {
    Hyd {area: h.area*f, width: h.width*f, k: h.k*f, dk: h.dk*f}
}

#[cfg(test)]
mod strips {
    use super::*;
    #[test]
    fn momentum_scaling() {
        let h=Hyd { area: 12., width: 4., k: 300., dk: 72. };
        for x in [0.2, 0.6, 1.] {
            let a=strip(h,x);
            for q in [-9.,0.,9.] {
                let values=momentum(a,a,Some(a),q*x,q*x,-0.1,0.3,90.);
                let reference=momentum(h,h,Some(h),q,q,-0.1,0.3,90.);
                assert!((values-x*reference).abs() < 1e-12);
            }
        }
    }
}
"""


def apply(text):
    def change(code, old, new, count=1):
        assert code.count(old) == count, old
        return code.replace(old, new)

    for m in ("mid[j]", "mid"):
        old = "momentum(h[j], h[j + 1], " + m + ", q[j], q[j + 1], z[j], z[j + 1], dx)"
        new = (
            "{let f=active_strip(ci);momentum(strip(h[j],f),strip(h[j+1],f),"
            + m
            + ".map(|p|strip(p,f)),q[j],q[j+1],z[j],z[j+1],dx)}"
        )
        text = change(text, old, new)
    term = "            let f2 = (qa + qb - qo[j] - qo[j + 1]) / (2.0 * dt)"
    text = change(
        text,
        term,
        """            let f=active_strip(ci);
            let (a,b,mid)=(strip(a,f),strip(b,f),mid.map(|p|strip(p,f)));
            let (s_new,ds_dza,ds_dzb)=(f*s_new,f*ds_dza,f*ds_dzb);
"""
        + term,
        2,
    )
    return text + METHOD


if __name__ == "__main__":
    build = valve_source.build
    with patch.object(
        valve_source, "build", lambda src, dst: build(Path(os.environ["ROOT"]), dst)
    ):
        TARGET.mkdir(exist_ok=True)
        os.chdir(TARGET)
        valve_source.configure()
        path = Path("build/valve") / MOD
        path.write_text(apply(path.read_text()))
