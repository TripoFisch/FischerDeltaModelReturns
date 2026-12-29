// Smooth wet reaches only. The return order is value, qa, za, qb, zb.
// This is a correction to momentum divided by dx at the call site.
fn pressure_mode(ci: usize) -> u8 {
    static MODES: std::sync::OnceLock<Vec<u8>> = std::sync::OnceLock::new();
    let modes = MODES.get_or_init(|| {
        std::env::var("RESEARCH_PRESSURE").unwrap().bytes()
            .map(|v| {assert!((b'0'..=b'2').contains(&v)); v-b'0'}).collect()
    });
    modes[ci]
}

#[allow(clippy::too_many_arguments)]
fn force_change(mode: u8, a: f64, b: f64, s: f64, qa: f64, qb: f64,
                za: f64, zb: f64, wa: f64, wb: f64, sa: f64, sb: f64) -> [f64;5] {
    if mode == 0 { return [0.;5] }
    if mode == 2 {
        let mean = 2. * a * b / (a+b);
        let ma = 2. * (b/(a+b)).powi(2) * wa;
        let mb = 2. * (a/(a+b)).powi(2) * wb;
        let diff = G*(zb-za);
        let k = G*(mean-s);
        return [k*(zb-za), 0., diff*(ma-sa)-k, 0., diff*(mb-sb)+k];
    }
    let (ua,ub) = (qa/a, qb/b);
    let u = 0.5*(ua+ub);
    let ke = 0.5*(ub*ub - ua*ua);
    let dq = qb-qa;
    let ra = 0.5*dq - s*ua + qa;
    let rb = 0.5*dq + s*ub - qb;
    [
        u*dq + s*ke - (qb*ub - qa*ua),
        ra/a - u + ua, sa*ke - ra*ua*wa/a,
        rb/b + u - ub, sb*ke - rb*ub*wb/b,
    ]
}

#[cfg(test)]
mod pressure_tests {
    use super::*;

    // Deliberately different endpoint widths and a moving middle area.
    fn wet(mode: u8, x: [f64;4]) -> [f64;5] {
        let [qa,za,qb,zb] = x;
        let (a,b,m) = (115.+21.*za, 70.+11.*zb, 93.+8.*(za+zb));
        force_change(mode, a,b,0.25*(a+b)+0.5*m,qa,qb,za,zb,21.,11.,9.25,6.75)
    }

    #[test]
    fn compare_slopes() {
        for mode in [0,1,2] {
            for q in [-200., -0.1, 0., 0.1, 200.] {
                for r in [-45., 0., 45.] {
                    let x = [q, 1., r, -0.8];
                    let g = wet(mode,x);
                    for j in 0..4 {
                        let mut hi=x;
                        let mut lo=x;
                        hi[j] += 1.0e-5;
                        lo[j] -= 1.0e-5;
                        let fd = (wet(mode,hi)[0] - wet(mode,lo)[0]) / 2.0e-5;
                        assert!((g[j+1]-fd).abs() <= 1.0e-6 * (1. + fd.abs()));
                    }
                }
            }
        }
    }

    #[test]
    fn preserves_head() {
        for mode in [1,2] {
            for (a,b,s) in [(50.,100.,80.), (100.,50.,80.)] {
                for q in [-220., -50., 0., 50., 220.] {
                    let dz = (q*q/(a*a)-q*q/(b*b))/(2.*G);
                    let base = q*q/b-q*q/a + G*s*dz;
                    let d = force_change(mode,a,b,s,q,q,0.,dz,8.,12.,4.,6.);
                    let rev = force_change(mode,b,a,s,-q,-q,dz,0.,12.,8.,6.,4.);
                    assert!((d[0]+base).abs() < 1.0e-10);
                    assert!((d[0]+rev[0]).abs() < 1.0e-10);
                    if q != 0. { assert!(base.abs() > 0.01); }
                    let flat = force_change(mode,a,a,a,q,2.*q,0.,dz,8.,8.,4.,4.);
                    assert!(flat[0].abs()<1.0e-10);
                }
            }
        }
    }
}
