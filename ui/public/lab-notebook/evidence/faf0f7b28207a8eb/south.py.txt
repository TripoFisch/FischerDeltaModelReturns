"""Independent South Delta pairing of two disjoint storage partitions."""
import sys

import motion
from moving_side import partition

ARMS = {"different":("mixed", "recent"), "uniform":("mixed", "mixed"),
        "turnover":("oldest", "oldest")}


def pair(w, g, tr, i, last, name, pool):
    cut, west = ARMS[name]
    first, charge, audit_cut = partition(w,g,tr,i,last,"cut_"+cut,pool)
    both, fill, audit_west = partition(first,g,tr,i,last,"west_"+west,pool)

    def step(r, block):
        charge(r, block)
        fill(r, block)

    def finish():
        left, _ = audit_cut()
        right, concentrations = audit_west()
        return {**left, **right}, concentrations
    return both, step, finish


if __name__ == "__main__":
    motion.partition = pair
    for case in sys.argv[1:]:
        motion.run(case,list(ARMS))
