"""Insert a local constitutive test in a byte-pinned private copy only."""
from pathlib import Path

CODE = """// Research-only local solve on a fully open, symmetric pool weir.
// No change to the control path, variable layout or physical discharge law.
#[derive(Clone,Copy,PartialEq)]
enum Trial {
    Original,
    Local,
    Direct,
    Guarded,
}

fn trial() -> Trial {
    static METHOD: std::sync::OnceLock<Trial> = std::sync::OnceLock::new();
    *METHOD.get_or_init(|| match std::env::var("STURGEON_PRIVATE_CREST").as_deref() {
        Ok("local") => Trial::Local,
        Ok("guarded") => Trial::Guarded,
        Ok("direct") => Trial::Direct,
        _ => Trial::Original,
    })
}

fn applies(d: &Device) -> bool {
    let critical = (4.0_f64 / 27.0).sqrt();
    d.shape == Shape::Weir && d.op == [1.0;2] && d.count == 1.0
        && d.coef.iter().all(|c| (c-critical).abs() < 1.0e-12)
}

/// Direction here is outward from the pool. For a provisional discharge u,
/// adjust the basin level by the water that *leaves* it. The scalar relation
/// is increasing in u and bracketed by zero and the rate obtained at u=0.
fn local_rate(d: &Device, zp: f64, zr: f64, q: f64, storage: f64) -> Option<[f64;4]> {
    let at_zero = d.flow(zp+storage*q,zr);
    let (mut lo,mut hi) = (at_zero.min(0.),at_zero.max(0.));
    let mut u = q.clamp(lo,hi);
    for _ in 0..40 {
        let level = zp-storage*(u-q);
        let law = d.law(level,zr);
        let target = law.qq.signum()*law.qq.abs().sqrt();
        if law.open && target == 0.0 {
            // An exactly level drowned pair has an unbounded direct slope.
            return None;
        }
        let inverse = if law.open { 0.5 / target.abs() } else { 0.0 };
        let inlet = law.d_from*inverse;
        let outlet = law.d_to*inverse;
        let scale = 1.+storage*inlet;
        let error = u-target;
        if error.abs() <= 1.0e-10 {
            // Divide the implicit row through by d(q-u)/dq = 1/scale.
            // Frozen area derivatives drop out at the common fixed point.
            return Some([scale*(q-u),1.,-inlet,-outlet]);
        }
        if error > 0. { hi=u; } else { lo=u; }
        let update = u-error/scale;
        u = if update.is_finite() && update>=lo && update<=hi { update } else { (lo+hi)/2. };
    }
    None
}

fn device_rows(s: &Structure, q: &[f64], zp: f64, zr: f64, params: &[f64],
               compliance: f64) -> Vec<[f64;4]> {
    let mut rows = s.device_equations(q,zp,zr,params);
    let storage = match trial() {
        Trial::Guarded => compliance,
        Trial::Direct => 0.,
        _ => return rows,
    };
    for (k,row) in rows.iter_mut().enumerate() {
        let d = s.device(k,params);
        if applies(&d) {
            if let Some(update) = local_rate(&d,zp,zr,q[k],storage) {
                *row = update;
            }
        }
    }
    rows
}

fn admissible(d: &Device,zp:f64,zr:f64,q:f64) -> bool {
    let target = d.flow(zp,zr);
    if !q.is_finite() || (q-target).abs()>1.0e-7 || ((zp-zr)*q<0. && q.abs()>1.0e-4) {
        return false;
    }
    let h = (zp.max(zr)-d.base).max(0.);
    if h==0. { return q.abs()<=1.0e-4; }
    let k = d.coef[0]*d.width*h.min(d.height)*(2.*G).sqrt();
    let head = (zp-d.base).max(0.)-(zr-d.base).max(0.);
    (q*q.abs()/(k*k)-head).abs()<=2.0e-4
}
"""
IMPLEMENT = """    fn accepts_crest(&self, own: &[f64], z: &[f64], params: &[f64]) -> bool {
        let mut at = 1+self.openings.len();
        for opening in &self.openings {
            if let Some(structure) = &opening.structure {
                for k in 0..structure.devices.len() {
                    let device = structure.device(k,params);
                    if applies(&device) && !admissible(&device,own[0],z[opening.node],own[at+k]) {
                        return false;
                    }
                }
                at += structure.devices.len();
            }
        }
        true
    }
"""
ACCEPT = """        // A small crest must close even when the river's largest channel
        // would make the global discharge increment test easy to pass.
        if trial()!=Trial::Original && !self.elements.iter().enumerate().all(|(e,el)| {
            let params = forcing.params.get(e).map_or(&[][..], Vec::as_slice);
            el.accepts_crest(&state.elements[e],&state.node_z,params)
        }) {
            return false;
        }
"""
HOOK = """    fn accepts_crest(&self, _own: &[f64], _z: &[f64], _params: &[f64]) -> bool {
        true
    }
"""
ROW = """let eqs = device_rows(s, qd, zp, z(o.node), ctx.params,
                    theta*dt / self.basin.surface(zp));"""


def patch(destination):
    assert destination.name=="src"
    assert (destination.parent/"snapshot.json").is_file()
    assert (destination.parent/"baseline.json").is_file()
    p = Path(destination)/"crates/fdmr-math/src/saint_venant/mod.rs"
    assert not p.is_symlink()
    source = p.read_text()
    solver = "impl Element for Pool {"
    gate = "let eqs = s.device_equations(qd, zp, z(o.node), ctx.params);"
    end = "        // Flooded areas have already routed their water."
    interface = "pub trait Element: fmt::Debug {"
    for anchor,change in ((solver,CODE+"\n"+solver+"\n"+IMPLEMENT),
                          (gate,ROW),(end,ACCEPT+end),(interface,interface+"\n"+HOOK)):
        assert source.count(anchor)==1
        source = source.replace(anchor,change)
    p.write_text(source)
