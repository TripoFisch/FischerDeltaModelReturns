"""Small regression from the registered amplitude check. Requires the isolated builds."""
import json
from pathlib import Path
import subprocess
import numpy as np
from wave_growth import directory,sha,HERE


def check():
    meta=json.loads((HERE/"wave-growth-build.json").read_bytes())
    lines="".join(f"23 23 {t} {e}\n" for t in (105,110,115) for e in (1.e-9,1.e-8,1.e-6))
    for name in ("original","equal","half","both"):
        binary=directory(name)/"model"
        assert sha(binary)==meta[name]["sha"]
        trial=subprocess.run([str(binary)],input=lines,text=True,capture_output=True,check=True,timeout=45)
        x=np.fromstring(trial.stdout,sep=" ").reshape(3,3,61,6)
        assert np.isfinite(x).all() and x[:,:,:,3].max()<1.e-10 and x[:,:,:,4].min()>=0
        gains=x[:,:,:,1].max(axis=2)
        if name=="half":
            assert (gains[1]>100.).all() and (gains[[0,2]]<100.).all()
        else:assert gains.max()<5.
        print(name,gains[1])


if __name__=="__main__":check()
