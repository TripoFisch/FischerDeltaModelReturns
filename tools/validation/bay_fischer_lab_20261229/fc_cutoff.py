"""Study-only arrival cutoff patch, exercised in disposable Rust modules."""

import subprocess
from difflib import unified_diff
from pathlib import Path
from tempfile import TemporaryDirectory

from fc_fetch import CACHE, HERE, ROOT, save

PATH = "crates/fdmr-math/src/parcel.rs"


def changes():
    original = (ROOT / PATH).read_text()
    before = "return t + dt * frac;"
    assert original.count(before) == 2
    lines = []
    for line in original.splitlines():
        if before not in line:
            lines.append(line)
            continue
        pad = line[: line.index(before)]
        lines.extend(
            [
                pad + "let arrival = t + dt * frac;",
                pad + "return if arrival <= t_end { arrival } else { f64::NAN };",
            ]
        )
    patched = "\n".join(lines) + "\n"
    patch = "".join(
        unified_diff(
            original.splitlines(True),
            patched.splitlines(True),
            "a/" + PATH,
            "b/" + PATH,
            n=0,
        )
    )
    path = HERE / "arrival-window.patch.txt"
    if path.exists():
        assert path.read_text() == patch
    else:
        path.write_text(patch)
    return original, patched


DRIVER = """
pub const G: f64 = 9.81;
pub mod rng;
pub mod dispersion;
pub mod original;
pub mod candidate;

#[test]
fn simultaneous_replay(){
   let mut n=0;
   let mut late=[0_usize;2];
   let mut same=[0_usize;2];
   for seed in [42,337,1201,1980] {
    for dt in [0.25,0.0625] {
     for end in [0.901,1.0,1.65,4.0] {
      let source: Vec<f64>=(0..4096).map(|i|[0.0,0.03,0.52,1.03][i%4]).collect();
      let old=original::reach_arrivals(&source,1.,1.,1.,0.01,0.,dt,end,seed);
      let new=candidate::reach_arrivals(&source,1.,1.,1.,0.01,0.,dt,end,seed);
      let bank=original::reach_arrivals_bank_storage(&source,1.,1.,1.,0.01,0.2,0.05,0.25,false,dt,end,seed);
      let fixed=candidate::reach_arrivals_bank_storage(&source,1.,1.,1.,0.01,0.2,0.05,0.25,false,dt,end,seed);
      for (kind,(a,b)) in [(old,new),(bank,fixed)].iter().enumerate(){
       for (&x,&y) in a.iter().zip(b.iter()){
        n+=1;
        if x.is_nan() {assert!(y.is_nan());}
        else if x>end {late[kind]+=1;assert!(y.is_nan());}
        else {same[kind]+=1;assert_eq!(x.to_bits(),y.to_bits());}
       }
      }
     }
    }
    // A terminal event exactly at the limit must be kept.
    let t=original::reach_arrivals(&[0.],1.,1.,1.,0.01,0.,0.25,5.,seed)[0];
    assert_eq!(candidate::reach_arrivals(&[0.],1.,1.,1.,0.01,0.,0.25,t,seed)[0],t);
    let b=original::reach_arrivals_bank_storage(&[0.],1.,1.,1.,0.01,0.,0.,0.25,true,0.25,5.,seed)[0];
    assert_eq!(candidate::reach_arrivals_bank_storage(&[0.],1.,1.,1.,0.01,0.,0.,0.25,true,0.25,b,seed)[0],b);
   }
   assert!(late[0]>0 && late[1]>0);
   println!("COUNTS {} {} {} {} {}",n,late[0],late[1],same[0],same[1]);
}
"""


def run():
    original, patched = changes()
    with TemporaryDirectory(dir=CACHE) as temp:
        folder = Path(temp)
        for name in ("rng", "dispersion"):
            (folder / (name + ".rs")).write_bytes(
                (ROOT / PATH).with_name(name + ".rs").read_bytes()
            )
        for name, code in (
            ("original", original),
            ("candidate", patched),
            ("check", DRIVER),
        ):
            (folder / (name + ".rs")).write_text(code)
        subprocess.run(
            [
                "rustc",
                "--edition=2024",
                "-C",
                "opt-level=2",
                "--test",
                "check.rs",
                "-o",
                "check",
            ],
            cwd=folder,
            check=True,
        )
        status = subprocess.run(
            ["./check", "--test-threads=1", "--nocapture"],
            cwd=folder,
            text=True,
            capture_output=True,
            check=True,
        )
        lines = status.stdout.splitlines()
        summary = next(line.split("COUNTS ")[1] for line in lines if "COUNTS " in line)
        names = [
            line.split(" ...")[0].split(" ", 1)[1]
            for line in lines
            if line.startswith("test ") and " ... " in line
        ]
        version = subprocess.run(
            ["rustc", "--version"], text=True, capture_output=True, check=True
        ).stdout.strip()
        assert "simultaneous_replay" in names and any(
            k.startswith("candidate::tests::") for k in names
        )
        save(
            "cutoff",
            {
                "versions": version,
                "tests": names,
                "counts": dict(
                    zip(
                        [
                            "events",
                            "native_late",
                            "bank_late",
                            "native_accepted_identical",
                            "bank_accepted_identical",
                        ],
                        map(int, summary.split()),
                        strict=True,
                    )
                ),
            },
        )


if __name__ == "__main__":
    run()
