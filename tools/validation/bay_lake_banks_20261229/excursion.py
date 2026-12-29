"""Match the transferable shoreline treatment to prelaunch travel distance."""
import csv
from functools import partial
import os
from pathlib import Path
import sys
from unittest.mock import patch

import bank_wedge
import transfer

ARMS={"through":"transfer_2","trapped":"banks_2","mosaic":"transfer_3"}


def selection(table,shape):
    stations=transfer.select(table,shape,"transfer_2")
    side=bank_wedge.survey(table,"banks_2")
    trial=table.name.split("-")[0]
    front={}
    with shape.open() as file:
        for r in csv.DictReader(file):
            uid=r["channel"]
            if uid not in stations or r["case"]!=trial:
                continue
            distance=min(float(r["positive"]),float(r["negative"]))
            spacing=float(r["length"])/(float(r["nsec"])-1)
            front[uid]=distance/spacing
    assert set(front)==set(stations)==set(side)
    wet={k:r for k,r in side.items() if front[k]<1}
    through={k:r for k,r in stations.items() if front[k]>=1}
    assert wet and through and len(wet)+len(through)==len(front)
    return wet,through,front


def choose(w,g,tr,i,last,name,pool,table,shape):
    wet,through,front=selection(table,shape)
    # Restrict the two existing selection functions for this construction only.
    with patch.object(bank_wedge,"survey",return_value=wet), patch.object(transfer,"select",return_value=through):
        if name=="trapped":
            active,step,finish=bank_wedge.partition(w,g,tr,i,last,ARMS[name],pool,table)
        else:
            active,step,finish=transfer.install(w,g,tr,i,last,ARMS[name],pool,table,shape)

    def report():
        details,values=finish()
        details["distance"]=dict(initial_mass=0.,final_mass=0.,ratio=front)
        return details,values
    return active,step,report


if __name__=="__main__":
    import motion
    for case in sys.argv[1:]:
        base=Path(os.environ["VAL"])/"bay_reaches_20261229"
        motion.partition=partial(choose,table=base/(case+"-replacement.csv"),
                                 shape=base/"analogue-shape.csv")
        motion.run(case,list(ARMS))
