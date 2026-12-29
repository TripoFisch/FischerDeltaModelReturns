"""Integrate the pressure alternatives with the previous exact controls."""
import csv
from functools import partial
import os
from pathlib import Path
import sys

import motion
from bank_response import ARMS, partition


def run(case, arms):
    val=Path(os.environ["VAL"])
    table=val/"bay_reaches_20261229"/"analogue-shape.csv"
    with table.open() as file:
        shapes={int(row["channel"]):{v:float(row[v]) for v in ("width","length","depth")}
                for row in csv.DictReader(file) if row["case"]==case
                and int(row["channel"]) in (205,206,213,297)}
    assert len(shapes)==4
    motion.partition=partial(partition,shapes=shapes)
    motion.run(case,arms)


if __name__=="__main__":
    run(sys.argv[1],sys.argv[2:] or list(ARMS))
