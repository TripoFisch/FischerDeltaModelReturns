"""Pass work between arms while imposing a nonnegative junction loss."""
from functools import partial
from pathlib import Path
import sys

import numpy as np
from shear import G
import generate_heads
import heads

CASES = ("common","near","far","mean","forks","groups","merge","speed")


def exchange(flux, area, direction, mode, grouping):
    speed = flux/area
    velocity = speed[:,:,None]*direction
    if grouping=="speed":
        velocity = abs(speed)[:,:,None]
    weight = abs(flux)
    if grouping in ("groups","merge"):
        masks = [flux<0]
        if grouping=="groups":
            masks.append(flux>0)
    else:
        masks = [np.ones_like(flux,dtype=bool)]
    loss = np.zeros_like(speed)
    for mask in masks:
        w = weight*mask
        total = w.sum(axis=1)[:,None]
        mixed = (w[:,:,None]*velocity).sum(axis=1) / total.clip(min=1.e-30)
        diff = velocity-mixed[:,None,:]
        work = (velocity*diff).sum(axis=2)/(2.*G)
        work[(w>0).sum(axis=1)<2] = 0.
        variance = (diff*diff).sum(axis=2)/(2.*G)
        assert abs((w*(work-variance)).sum(axis=1)).max()<1.e-8
        loss += mask*work
    kinetic = speed**2/(2.*G)
    if mode=="forks":
        kinetic[2] = 0.
        loss[2] = 0.
    return -kinetic-np.sign(flux)*loss,loss


def step(net,q,picks,branches,area,direction,mode):
    name = mode if mode in ("near","far","forks","mean") else "scatter"
    return heads.advance(net,q,picks,branches,area,direction,name,
                         closure=partial(exchange,grouping=mode))


if __name__=="__main__":
    generate_heads.main(Path(sys.argv[1]),Path(sys.argv[2]),CASES,step)
