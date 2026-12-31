"""Integrate pressure terms through the proposed transition into interior channels."""
from functools import partial
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
from numpy.polynomial.legendre import leggauss

import passage
from passage import geometry as initial, FT, G, DT
from generate_wet import run

OPTIONS = ("wide","narrow","center","recovery","internal","open","parallel")


def terms(net,ids,mode,count):
    frac,area,_,_ = initial(net,ids,"connected")
    distances = .5*np.sqrt(area)
    lengths = np.r_[distances,distances.sum()]
    roughness = np.r_[net["n"][ids],net["n"][ids].mean()]
    width,depth = {"wide":(90,8.3),"narrow":(45,7.3)}.get(mode,(67.5,7.8))
    multiplicity = 2 if mode=="parallel" else 1
    w0 = np.array([531.,394.,395.])*FT/multiplicity
    d0 = np.array([8.9,8.3,8.3])*FT
    slope0 = np.array([2.,2.,2.5])
    active = np.ones(3)
    if mode=="internal":
        active[:2] = 0.
    if mode=="open":
        active[2] = 0.

    def hydraulic_terms(x):
        fraction = x*active
        w = w0+(width*FT-w0)*fraction
        d = d0+(depth*FT-d0)*fraction
        slope = slope0+(2.5-slope0)*fraction
        section = (w+slope*d)*d
        perimeter = w+2*d*np.sqrt(1+slope*slope)
        return section, section/perimeter

    z,weight = leggauss(count)
    a,radius = hydraulic_terms((1.+z[:,None])*.5)
    inertia = lengths/(G*DT)*(.5*weight@(1./a))
    friction = lengths*roughness**2*(.5*weight@(1./(a**2*radius**(4/3))))
    section,_ = hydraulic_terms(0. if mode=="recovery" else 1.)
    resistance = friction+1./(2.*G*section**2)
    return frac,area,inertia/multiplicity,resistance/multiplicity**2


def geometry(net,ids,prior,case):
    assert prior=="connected" and case in OPTIONS
    values = terms(net,ids,case,16)
    check = terms(net,ids,case,32)
    for x,y in zip(values,check,strict=True):
        np.testing.assert_allclose(x,y,rtol=1.e-6,atol=0.)
        assert (x>0).all()
    return values


def advance(net,stage,picks,locations,mode):
    # Reuse the sealed solver unchanged in this single-threaded research script.
    with patch.object(passage,"geometry",partial(geometry,case=mode)):
        return passage.advance(net,stage,picks,locations,"connected")


if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]),options=OPTIONS,solve=advance)
