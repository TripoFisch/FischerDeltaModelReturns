"""Gate sensors at documented distances using the modeled water and previous triggers."""
from unittest.mock import patch
import sys
from fdmr_plugins.dsm2 import operate
import gate_cases
from marsh import clock, schedule, save

ARMS = ("speed", "head", "both")
ACTIVE = ("aug19","sep03","nov02","nov19")


def replay(c,a):
    assert c in ACTIVE and a in ARMS
    issue, end = clock(c)
    # Rules capture the unbound method while reading the historical HYDRO
    # prelude. Interpose on its common Water class and guard the actual receiver.
    old_speed = operate.Water.chan_vel
    old_head = operate.Water.chan_stage
    hits = {"velocity":0,"head":0}
    read_speed = a in ("speed","both")
    read_head = a in ("head","both")

    def velocity(w,ch,d):
        if read_speed and isinstance(w,operate.OurWater) and w.time>issue and ch==512 and d==5750:
            hits["velocity"]+=1
            assert w.length(ch)==7234.0
            d=w.length(ch)-300
        # Read both the velocity's flow and its wetted area at the new section.
        return old_speed(w,ch,d)

    def stage(w,ch,d):
        if read_head and isinstance(w,operate.OurWater) and w.time>issue and ch==512 and d==6038:
            hits["head"]+=1
            assert w.length(ch)==7234.0
            d=w.length(ch)
        return old_head(w,ch,d)

    def holding(c,arm,t,x):
        assert arm==a
        return schedule(c,"hold",t,x)

    with (patch.object(operate.Water,"chan_vel",velocity),
          patch.object(operate.Water,"chan_stage",stage),
          patch.object(gate_cases,"schedule",holding)):
        gate_cases.run(c,a)
    assert (hits["velocity"]>0)==read_speed and (hits["head"]>0)==read_head, hits
    save(c+"-"+a+"-calls.json",hits)


if __name__=="__main__":
    for arm in sys.argv[2:]:
        replay(sys.argv[1],arm)
