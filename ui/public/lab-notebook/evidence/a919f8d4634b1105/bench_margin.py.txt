"""Analytical and one-step checks. Run in the trusted research environment."""
import numpy as np

from strip_depth import profile, inventory
from margin_water import diffuse, Lateral, Passage, sizes
from fragility import contrast


def profiles():
    z=np.arange(4,dtype=float)
    area=np.linspace(.01,4.5,257)
    # Uniform depth has a single speed. A symmetric linear bank with
    # width proportional to stage gives 1 - (2*10/3)/(8/3)^2 = 1/16.
    flat=profile((z,np.full(4,5.),None),area)
    triangle=profile((z,z,None),area)
    np.testing.assert_allclose(flat,0.,atol=1.e-14)
    np.testing.assert_allclose(triangle,1./16.,atol=1.e-14)
    assert profile((z,[0.,3.,2.,4.],None),area)=="narrow"
    assert profile((z,z,None),area*3)=="outside"
    key=(area,triangle,{"fraction":1./16.})
    goal=np.array([0.,area[0],2.0,4.5,6.0])
    np.testing.assert_allclose(inventory(key,goal,"depth_1"),goal/16.)
    np.testing.assert_allclose(inventory(key,goal,"depth_2"),np.maximum(goal-area[0],0.)/16.)
    np.testing.assert_allclose(inventory(key,goal,"depth_3"),goal/16.)


def transverse():
    mobile=np.array([1.,6.])
    v=np.array([5.,4.])
    side=np.array([12.,2.])
    saved=mobile*v+side
    diff=mobile-side/2.
    assert diffuse(mobile,v,side,2.,.25)<1.e-12
    np.testing.assert_allclose(mobile*v+side,saved)
    np.testing.assert_allclose(mobile-side/2.,diff*.75)
    assert diffuse(mobile,v,side,2.,1.)<1.e-12
    np.testing.assert_allclose(mobile,side/2.)
    x=np.array([3.,8.])
    zone=Lateral(np.array([2.,3.,2.]),x,np.array([0.,.7,.7]))
    v=np.array([2.,4.])
    for j in [1,2]:
        zone.move(j,v,x)
        np.testing.assert_allclose(x,[3.,8.])
    assert zone.receipt(2,300,0.)["diffusion_error"]<1.e-12


def series():
    path=Passage(np.array([4.,6.,4.]),np.array([0.]),[.5,.5])
    x,v=np.array([1.]),np.array([5.])
    path.move(1,v,x)
    np.testing.assert_allclose(path.c,[.5,1./6.])
    x[0]=0.
    path.move(2,v,x)
    np.testing.assert_allclose(path.c,[5./12.,1./6.])
    np.testing.assert_allclose(x,[1./6.])
    assert path.receipt(1,300,0.)["max_transfer_error"]<1.e-12
    for name in ("tongue_1","tongue_2","tongue_3"):
        water=40.+np.sin(np.arange(100)*.6)
        path=Passage(water,np.array([3.]),sizes(name))
        x,v=np.array([3.]),np.array([60.])
        for j in range(1,len(water)):
            path.move(j,v,x)
            np.testing.assert_allclose(v[0]+water[j],100.)
            np.testing.assert_allclose(x,3.)
        assert path.receipt(1,300,0.)["max_transfer_error"]<1.e-10


def readings():
    a=np.array([50.,100.,200.])
    old=np.array([55.,97.,208.])
    new=np.array([51.,98.,207.])
    r=contrast(old,new,a)
    for delta,key in ((a*np.sign(old-new),"independent"),(a,"systematic")):
        vals=[contrast(old,new,a+sgn*delta*.01)["score"] for sgn in [-1.,1.]]
        np.testing.assert_allclose(min(vals),r["score"]-.01*r[key])
    values=[contrast(*[np.delete(x,i) for x in (old,new,a)])["score"] for i in range(3)]
    assert min(values)==r["without_one"]


if __name__=="__main__":
    profiles()
    transverse()
    series()
    readings()
    print("Passed depth moments, conservative mixing, compartment order and uncertainty checks")
