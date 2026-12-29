"""Private derivative of the frozen scalar solver for a second exterior level."""
from pathlib import Path
import subprocess

import discovery_tank as dt
from discovery_tank import HERE,sha,MC,save

WORK=MC/"discovery/west"
EXE=WORK/"western"
SRC=WORK/"western.rs"


def modified():
    proof=dt.read("discovery-tank-build.json")
    assert sha(dt.SRC)==proof["source"]
    s=dt.SRC.read_text()
    for before,after in (
        ("fn run(pond: &Pond, h: &[f64], args:","fn run(pond: &Pond, h: &[f64], w: &[f64], args:"),
        ("force(h, tick - shift) + offset","force(h, tick) + offset + shift * force(w, tick)"),
        ("    let trials = next(&mut data) as usize;", "    let west: Vec<f64> = (0..points).map(|_| next(&mut data)).collect();\n    let trials = next(&mut data) as usize;"),
        ("run(&pond, &source, &params,", "run(&pond, &source, &west, &params,")):
        assert s.count(before)==1
        s=s.replace(before,after)
    return s


def main():
    assert WORK.resolve().is_relative_to(MC.resolve())
    WORK.mkdir(exist_ok=True)
    SRC.write_text(modified())
    lines=[]
    for test in (True,False):
        dest="test" if test else EXE.name
        cmd=["rustc","--edition","2021","-O","-C","codegen-units=1"]+(["--test"] if test else [])+[SRC.name,"-o",dest]
        subprocess.run(cmd,cwd=WORK,check=True)
        lines.append(cmd)
        if test:
            data=subprocess.check_output([str(WORK/dest),"--test-threads=1"],text=True)
            assert "3 passed" in data
    save("discovery-west-build.json",dict(source=sha(SRC),original=sha(dt.SRC),version=subprocess.check_output(["rustc","--version"],text=True).strip(),binary=sha(EXE),commands=lines,tests=data.splitlines()))


if __name__=="__main__":main()
