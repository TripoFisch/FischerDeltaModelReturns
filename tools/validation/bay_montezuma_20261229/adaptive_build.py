"""Build an offline experimental extension only within MC/step, never install it."""
from difflib import unified_diff
from hashlib import sha256 as sha256
import json as json
import os
from pathlib import Path
import shutil
import subprocess
import sys as sys
from marsh import HERE,MC,save,sha

SOURCE=Path(os.environ["ROOT"])
BASE=MC/"step"
SRC=BASE/"source"
LIB=BASE/"lib"
METHOD="crates/fdmr-math/src/saint_venant/mod.rs"
BINDING="crates/fdmr-py/src/lib.rs"
PRIVATE="fdmr_py.so"


def edit(file,old,new):
    assert file.count(old)==1
    return file.replace(old,new)


def changes(name,code):
    """Bound every substitution to this exact experimental version."""
    if name==METHOD:
        old="""            Err(_) => {
                let saved = ws.old.clone();"""
        new="""            Err(retry) => {
                eprintln!("MZ_CAUSE {dt} {retry:?}");
                let saved = ws.old.clone();"""
        return edit(code,old,new)
    assert name==BINDING
    code=edit(code,"                max_iterations: 40,",'''                max_iterations: match std::env::var("MZ_ITERS").as_deref() {
                    Ok("80") => 80,
                    Ok("160") => 160,
                    _ => 40,
                },''')
    old="""        let (taken, _) = net
            .step_adaptive_fast_observed(
                &mut self.state,
                &mut self.ws,
                self.dt,
                &before,
                f,
                &self.set,
                HALVINGS,"""
    new='''        // Research-only counterfactual. Preserve original forcing at all
        // decision times, just as when a rejected step needs halving.
        let forced = std::env::var("MZ_HALVE").unwrap_or_default()
            .split(',').any(|v| v.parse::<usize>().ok() == Some(i + 1));
        let mid;
        let intervals: Vec<(&Forcing, &Forcing, f64, u32)> = if forced {
            mid = Forcing::between(&before, f, 0.5);
            vec![(&before, &mid, dt / 2.0, HALVINGS - 1), (&mid, f, dt / 2.0, HALVINGS - 1)]
        } else {
            vec![(&before, f, dt, HALVINGS)]
        };
        let mut taken = 0;
        for (a, b, step, remaining) in intervals {
        let (count, _) = net
            .step_adaptive_fast_observed(
                &mut self.state,
                &mut self.ws,
                step,
                a,
                b,
                &self.set,
                remaining,'''
    code=edit(code,old,new)
    return edit(code,"""        if taken > 1 {
            self.in_parts += 1;""",'''        taken += count;
        }
        if taken > 1 {
            eprintln!("MZ_HALVED {} {} {}", i + 1, taken, forced);
            self.in_parts += 1;''')


def build():
    assert BASE.resolve().parent==MC.resolve() and not BASE.is_symlink()
    BASE.mkdir(exist_ok=True)
    SRC.mkdir(exist_ok=True)
    LIB.mkdir(exist_ok=True)
    sources=[SOURCE/"Cargo.toml",SOURCE/"Cargo.lock",*(SOURCE/"crates").glob("*/Cargo.toml"),
             *(SOURCE/"crates").glob("*/src/**/*.rs")]
    members={}
    for p in sorted(sources):
        assert p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(SOURCE.resolve())
        dest=SRC/p.relative_to(SOURCE)
        assert dest.resolve().is_relative_to(SRC.resolve()) and not dest.is_symlink()
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,dest)
        members[p.relative_to(SOURCE).as_posix()]=sha(p)
    assert METHOD in members and BINDING in members
    result={}
    diff=""
    for f in (METHOD,BINDING):
        old=(SRC/f).read_text()
        new=changes(f,old)
        (SRC/f).write_text(new)
        result[f]=dict(before=members[f],modified=sha(SRC/f))
        diff+="".join(unified_diff(old.splitlines(True),new.splitlines(True),"a/"+f,"b/"+f))
    patch=HERE/"adaptive-step-private.txt"
    patch.write_text(diff)
    job=["cargo","build","--offline","--frozen","--release","--jobs","1","-p","fdmr-py"]
    target=BASE/"target"
    assert target.resolve().parent==BASE.resolve()
    env=dict(os.environ,CARGO_TARGET_DIR=str(target),CARGO_NET_OFFLINE="true")
    subprocess.run(job,cwd=SRC,env=env,check=True,timeout=1180)
    binary=target/"release"/"libfdmr_py.so"
    assert binary.resolve().is_relative_to(target.resolve()) and not (LIB/PRIVATE).is_symlink()
    shutil.copyfile(binary,LIB/PRIVATE)
    normal=Path(os.environ["RESEARCH"])/"native"/PRIVATE
    receipt=dict(command=job,inputs=members,source_patch=sha(patch),changes=result,
             binding=sha(LIB/PRIVATE),original=sha(normal),rust=subprocess.check_output(
              ["rustc","--version"],text=True).strip(),copied=len(sources))
    save("adaptive-step-build.json",receipt)
    print(receipt["binding"],receipt["original"],len(members))


if __name__=="__main__":build()
