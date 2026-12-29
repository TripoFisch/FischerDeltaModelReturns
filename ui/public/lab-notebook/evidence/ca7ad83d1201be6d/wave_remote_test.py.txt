"""Prepare a test-only diff in guest scratch. Never write the native repository."""
import json
import subprocess
from difflib import unified_diff
from wave_remote import ROOT,local,KERNEL,HERE,save,sha

TEST = """    #[test]
    fn isolated_deep_cell_does_not_pump_standing_wave() {
        // A dry column separates the two bodies of still water. The deeper
        // cell affects the block's Courant limit but can do no work on the
        // main basin. At this depth and host interval repeating a clipped
        // last substep each cycle used to amplify mode (23, 23).
        let side = 24;
        let cols = side + 2;
        let depth: f64 = 0.0968;
        let mut grid = basin(cols, side, 0.1, depth, 0.0);
        grid.scheme = Scheme::Explicit;
        for c in 0..grid.bed.len() {
            if c % cols >= side {
                grid.bed[c] = None;
            }
        }
        let isolated = side + 1;
        grid.bed[isolated] = Some(-((G * depth).sqrt() + 0.13).powi(2) / G);
        let mut water = grid.at_rest(0.0);
        let mode = |i: usize| {
            let angle = 23.0 * std::f64::consts::PI * (i as f64 + 0.5) / side as f64;
            angle.cos()
        };
        for c in 0..water.eta.len() {
            if c % cols < side {
                water.eta[c] = 1.0e-8 * mode(c % cols) * mode(c / cols);
            }
        }
        let energy = |w: &Water| {
            let potential = w.eta.iter().map(|z| z * z).sum::<f64>();
            let kinetic = w.u.iter().chain(&w.v).map(|v| v * v).sum::<f64>();
            potential + depth / G * kinetic
        };
        let initial = energy(&water);
        let volume = grid.volume(&water);
        for _ in 0..60 {
            grid.advance(&mut water, 0.1, &[], &[], (0.0, 0.0));
            assert_eq!(water.eta[isolated], 0.0);
            assert!((grid.volume(&water) - volume).abs() < 1.0e-10 * volume);
            assert!(energy(&water) < 5.0 * initial);
        }
    }

"""


def run():
    source=KERNEL.read_text()
    anchor="    #[test]\n    fn still_water_over_an_uneven_bed_stays_still()"
    assert source.count(anchor)==1
    new=source.replace(anchor,TEST+anchor)
    path="crates/fdmr-math/src/shallow2d.rs"
    diff="".join(unified_diff(source.splitlines(True),new.splitlines(True),"a/"+path,"b/"+path))
    patch=HERE/"wave-remote-test.txt"
    patch.write_text(diff)
    result={}
    for variant in ("original","equal"):
        work=ROOT/("test-"+variant)
        work.mkdir(exist_ok=True)
        original=local(variant)/KERNEL.name
        assert sha(original)==json.loads((HERE/"wave-remote-build.json").read_bytes())[variant]["kernel"]
        body=original.read_text()
        assert body.count(anchor)==1
        target=work/KERNEL.name
        target.write_text(body.replace(anchor,TEST+anchor))
        harness=work/"check.rs"
        harness.write_text("#![allow(dead_code)]\npub const G:f64=9.81;\nmod shallow2d;\n")
        cmd=["rustc","--test","--edition=2024","-C","opt-level=2",harness.name,"-o","suite"]
        subprocess.run(cmd,cwd=work,check=True,timeout=210)
        run=subprocess.run([str(work/"suite"),"--test-threads=1"],capture_output=True,text=True,timeout=110)
        summary=run.stdout.splitlines()
        print(variant,run.returncode,summary[-2:])
        assert ("12 passed; 1 failed" if variant=="original" else "13 passed; 0 failed") in run.stdout
        assert ("isolated_deep_cell_does_not_pump_standing_wave ... FAILED" in run.stdout)==(variant=="original")
        result[variant]=dict(command=cmd,source=sha(original),patched=sha(target),test=sha(patch),
                      harness=sha(harness),result=summary,code=run.returncode)
    save("wave-remote-test.json",result)


if __name__=="__main__":run()
