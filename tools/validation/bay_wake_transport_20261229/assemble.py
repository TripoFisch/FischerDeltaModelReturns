"""Assemble the common comparisons and check integration-step sensitivity."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from flow import MODES


def main():
    sizes,ledger,items = [],[],dict(scores=[],turns=[])
    for run in (24,21):
        for n in (4,8):
            for extra in ("","-vertical"):
                name = f"r{run}-s{n}"+extra
                data = json.loads(Path(name+"-audit.json").read_text())
                if not extra:
                    a = data["input"]
                    if n==4:
                        sizes.append(a)
                assert a==sizes[-1]==data["input"]
                for law,x in data["records"].items():
                    assert "failed_frame" not in x
                    x['inner'] = x.pop('steps')
                    ledger.append(dict(run=run,steps=n,law=law,**x))
                for key,frames in items.items():
                    table = pd.read_csv(f"{name}-{key}.csv")
                    if key=="turns":
                        table = table.rename(columns={"method":"law"})
                        table.insert(0,"steps",n)
                        table.insert(0,"run",run)
                    if extra:
                        duplicate = table.law.isin(["drag","uniform"])
                        check = frames[-1]
                        pd.testing.assert_frame_equal(table[duplicate].reset_index(drop=True),
                            check[check.law.isin(["drag","uniform"])].reset_index(drop=True))
                        table = table[~duplicate]
                    frames.append(table)
    for name,records in [("runs",sizes),("ledger",ledger)]:
        pd.DataFrame(records).to_csv(name+".csv",index=False,float_format="%.12g")
    for key,frames in items.items():
        a = pd.concat(frames,ignore_index=True)
        assert not a.duplicated(["run","steps","zone","law","cut" if key=="scores" else "toward"]).any()
        a.to_csv(key+".csv",index=False,float_format="%.10g")
    rows = []
    for case in sizes:
        run = case["run"]
        for mode in MODES:
            def field(n):
                label = f"r{run}-s{n}"+("-vertical" if mode in MODES[5:] else "")
                return np.load(Path(label)/(mode+".npy"),mmap_mode="r")[case["n"]:,:,0]
            diff = field(8)-field(4)
            rows.append(dict(run=run,law=mode,n=diff.size,rms_change=np.sqrt(np.mean(diff**2)),
                             max_change=abs(diff).max()))
            if mode=="bulk":
                def compare(n):
                    return np.load(Path(f"r{run}-s{n}")/"perturbation.npy",mmap_mode="r")[case["n"]:,:,0]
                for n in (4,8):
                    assert abs(field(n)-compare(n)).max()<1.e-12
    pd.DataFrame(rows).to_csv("refinement.csv",index=False,float_format="%.10g")


if __name__=="__main__":
    main()
