"""Transfer the registered width rule to other surveyed waterways."""
import csv
from functools import partial
import os
from pathlib import Path
import sys

import numpy as np

from bank_wedge import survey

ARMS=["transfer_1","transfer_2","transfer_3"]


def select(table,shape,name):
    chosen=survey(table,"banks_2")
    if name=="transfer_1":
        with table.open() as file:
            narrow={r["channel"] for r in csv.DictReader(file) if r["narrow"]=="True"}
        chosen={k:v for k,v in chosen.items() if k in narrow}
    case=table.name.split("-")[0]
    with shape.open() as file:
        fields=("width","length","depth","variation","nsec","covered")
        result={r["channel"]:{k:float(r[k]) for k in fields}
                for r in csv.DictReader(file) if r["case"]==case and r["channel"] in chosen}
    assert result and set(chosen)==set(result)
    return result


def install(w,g,tr,i,last,name,pool,table,shape):
    import bank_response
    import bank_wedge
    from pairing import component
    chosen=select(table,shape,name)
    if name=="transfer_3":
        active,step,finish=bank_wedge.partition(w,g,tr,i,last,"banks_2",pool,table)
    else:
        active,step,finish=bank_response.partition(w,g,tr,i,last,"control",pool,{})
    lengths=tr.net.dispersion
    original=lengths.copy()
    rows={}
    for key,r in chosen.items():
        uid=int(key)
        assert r["nsec"]>=3 and r["covered"]==1.
        row=component(w,g,i,uid,r,0)
        assert row["extra"]>=0 and np.isfinite(row["extra"])
        lengths[g.channel_ids.index(uid)]=row["after"]
        rows[key]=row

    def report():
        details,whole=finish()
        lengths[:]=original
        details["geometry"]=dict(initial_mass=0.,final_mass=0.,channels=rows)
        return details,whole
    return active,step,report


if __name__=="__main__":
    import motion
    for case in sys.argv[1:]:
        base=Path(os.environ["VAL"])/"bay_reaches_20261229"
        motion.partition=partial(install,table=base/(case+"-replacement.csv"),
                                 shape=base/"analogue-shape.csv")
        motion.run(case,ARMS)
