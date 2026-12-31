"""Reassign the same dissipation using a shared speed-based junction resistance."""
from functools import partial
from pathlib import Path
import sys

import numpy as np

import generate_heads
import heads
from shear import G

CASES = ("merge","scatter","near","far","mean","forks","quadratic_merge","quadratic_scatter")


def apportioned(flux, area, direction, mode, power):
    _,reference = heads.local(flux,area,direction,mode)
    work = (abs(flux)*reference).sum(axis=1,keepdims=True)
    speed = flux/area
    weights = abs(speed)**power
    amount = (abs(flux)*weights).sum(axis=1,keepdims=True)
    coefficient = np.divide(work,amount,out=np.zeros_like(work),where=amount>0.)
    loss = weights*coefficient
    assert abs((abs(flux)*loss).sum(axis=1,keepdims=True)-work).max() < 1.e-8
    kinetic = speed**2/(2.*G)
    if mode=="forks":
        kinetic[2] = 0.
    return -kinetic-np.sign(flux)*loss,loss


def step(net,q,picks,branches,area,direction,mode):
    power = 2 if mode.startswith("quadratic_") else 1
    name = mode.removeprefix("quadratic_")
    return heads.advance(net,q,picks,branches,area,direction,name,
                         closure=partial(apportioned,power=power))


if __name__=="__main__":
    generate_heads.main(Path(sys.argv[1]),Path(sys.argv[2]),CASES,step)
