"""Build isolated acoustic candidates; leave all shared builds unchanged."""
from difflib import unified_diff
import json
import subprocess
import sys
import time

from sill_block import HERE,WORK,KERNEL,CASES,sha,save,run
from sill_modes import VARIANTS,INTERVALS


def patched(kind):
    old=KERNEL.read_text()
    new=old
    key="Scheme::Explicit => COURANT * dx / (wave + umax),"
    assert new.count(key)==1
    if kind in ("half","both"):
        new=new.replace(key,key.replace("COURANT","(0.5 * COURANT)"))
    if kind in ("equal","both"):
        anchor="            .min(dt - t);\n            let frac"
        assert new.count(anchor)==1
        new=new.replace(anchor,"""            .min(dt - t);
            // Unequal acoustic steps can amplify short surface waves even
            // when each step separately satisfies the Courant limit.
            // Divide the time left as evenly as the current bound allows.
            // Check the bound again after the water has moved.
            let step = match self.scheme {
                Scheme::Explicit => (dt - t) / ((dt - t) / step).ceil(),
                Scheme::SemiImplicit => step,
            };
            let frac""")
    assert (new==old)==(kind=="original")
    return old,new


def local(kind):
    return WORK if kind=="original" else WORK/kind


def build():
    receipt=json.loads((HERE/"sill-block-build.json").read_bytes())
    assert sha(KERNEL)==receipt["kernel"] and sha(HERE/"sill_block.rs")==receipt["harness"]
    assert sha(WORK/"model")==receipt["binary"]
    data={"original":receipt}
    for k in VARIANTS[1:]:
        root=local(k)
        assert not root.is_symlink() and root.resolve().is_relative_to(WORK.resolve())
        root.mkdir(exist_ok=True)
        old,new=patched(k)
        f="crates/fdmr-math/src/shallow2d.rs"
        patch=HERE/("sill-acoustic-"+k+".txt")
        patch.write_text("".join(unified_diff(old.splitlines(True),new.splitlines(True),
                                          fromfile="a/"+f,tofile="b/"+f)))
        (root/KERNEL.name).write_text(new)
        (root/"sill_block.rs").write_bytes((HERE/"sill_block.rs").read_bytes())
        cmd=receipt["command"]
        assert cmd==["rustc","--edition=2024","-C","opt-level=3","-C","codegen-units=1",
                    "sill_block.rs","-o","model"]
        subprocess.run(cmd,cwd=root,timeout=120,check=True)
        data[k]=dict(command=cmd,binary=sha(root/"model"),source=sha(root/KERNEL.name),patch=sha(patch))
    assert len({r["binary"] for r in data.values()})==4
    save("sill-acoustic-build.json",data)


def scenarios(kind):
    assert kind in VARIANTS
    yield "rest","explicit","direct",10,20
    yield "A1","semi","direct",10,960
    for c in CASES:
        yield c,"explicit","direct",10,960
    for c in ("A1","expansion"):
        # Expose both exchange modes. The original is already in WORK.
        for v in ("weighted","weighted-face"):
            yield c,"explicit",v,10,960
        yield c,"explicit","direct",40,960
    if kind in ("original","equal"):
        for ts in INTERVALS[1:-1]:
            for c in ("A1","expansion"):
                yield c,"explicit","direct",ts,960


def launch(kinds,limit):
    if kinds==["original"]:
        data={"original":json.loads((HERE/"sill-block-build.json").read_bytes())}
    else:data=json.loads((HERE/"sill-acoustic-build.json").read_bytes())
    start=time.perf_counter()
    for k in kinds:
        path=local(k)
        assert sha(path/"model")==data[k]["binary"]
        for c,m,v,t,end in scenarios(k):
            if time.perf_counter()-start>limit:
                print("Continue",k,c,m,v,t,flush=True)
                return
            run(path/"model",path,c,m,v,t,end)


if __name__=="__main__":
    if sys.argv[1]=="build":build()
    else:launch(sys.argv[2:],int(sys.argv[1]))
