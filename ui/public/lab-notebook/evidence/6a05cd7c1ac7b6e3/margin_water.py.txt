"""Conservative exchange after water is partitioned, one inventory per cell."""
import numpy as np
from moving_side import Side


def diffuse(x,v,mass,hold,blend):
    # The contrast decays exponentially toward the common concentration.
    # Both containers see convex updates with opposite changes in tracer mass.
    assert 0.<=blend<=1. and hold>0 and v.min()>0
    total=v*x+mass
    old=x.copy()
    x+=blend*(mass-hold*old)/(v+hold)
    mass+=blend*(hold*old-mass)*v/(v+hold)
    assert x.min()>=0 and mass.min()>=0
    return np.max(abs(total-v*x-mass))


class Lateral(Side):
    def __init__(self,volumes,x,blend):
        super().__init__(volumes,x,"mixed")
        self.blend=blend
        self.diff_error=0.
        assert len(blend)==len(volumes) and min(blend)>=0 and max(blend)<=1.

    def move(self,j,volume,x):
        value=super().move(j,volume,x)
        if self.water>0 and self.blend[j]>0:
            err=diffuse(x,volume,self.mass,self.water,self.blend[j])
            self.diff_error=max(self.diff_error,err)
            self.minimum=min(self.minimum,x.min())
            value=self.mass.sum()
        return value

    def receipt(self,count,duration,error):
        data=super().receipt(count,duration,error)
        return dict(data,blend_mean=self.blend[1:].mean(),blend_peak=self.blend[1:].max(),
                    diffusion_error=self.diff_error)


def sizes(law):
    # Partition only the rear portion of the western arm, using the mapped
    # half-route and two independent choices of apparent interior width.
    width=45.3 if law=="tongue_2" else 88.
    approach=.5*3069.72*width/(1.255e6*(1-.3722))
    n=2 if law=="tongue_3" else 1
    return [approach/n]*n+[1.-approach]


class Passage:
    """Mixed compartments arranged in series, with a single exterior opening."""
    def __init__(self,volumes,x,fractions):
        assert x.size==1 and abs(sum(fractions)-1.)<1.e-12 and min(fractions)>0
        self.v=volumes
        self.frac=fractions
        self.c=[float(x[0])]*len(fractions)
        self.water=volumes[0]
        self.initial=float(self.water*x[0])
        self.mass=self.initial
        self.error=self.initial_water_error=0.
        self.entered=self.released=0.
        self.minimum=float(x[0])

    def move(self,j,volume,x):
        prior=self.water
        self.water=self.v[j]
        delta=self.water-prior
        former=volume[0]*x[0]+self.mass
        if delta>0.:
            self.entered+=delta
            crossing=delta
            incoming=x[0]
            for k,f in enumerate(self.frac):
                mixed=(prior*f*self.c[k]+crossing*incoming)/(prior*f+crossing)
                crossing-=delta*f
                incoming=self.c[k]=mixed
            assert abs(crossing)<1.e-6
        elif delta<0.:
            self.released-=delta
            crossing=0.
            incoming=0.
            for k in reversed(range(len(self.c))):
                f=self.frac[k]
                mixed=(prior*f*self.c[k]+crossing*incoming)/(prior*f+crossing)
                crossing-=delta*f
                incoming=self.c[k]=mixed
            assert abs(crossing+delta)<1.e-6
            x[0]=(volume[0]*x[0]+crossing*incoming)/(volume[0]+crossing)
        volume[0]-=delta
        self.mass=self.water*sum(c*f for c,f in zip(self.c,self.frac))
        self.minimum=min(self.minimum,x[0],*self.c)
        assert self.minimum>=0 and volume[0]>0 and self.water>0
        self.error=max(self.error,abs(volume[0]*x[0]+self.mass-former))
        self.initial_water_error=max(self.initial_water_error,
                                     abs(self.v[0]+self.entered-self.released-self.water))
        return self.mass

    def receipt(self,count,duration,error):
        assert count==1 and max(error,self.initial_water_error)<1.e-4
        return dict(cells=count,initial=self.v[0],maximum=self.v.max(),minimum=self.v.min(),
                    final=self.water,initial_mass=self.initial,final_mass=self.mass,
                    entered=self.entered,released=self.released,minimum_ec=self.minimum,
                    water_error=max(error,self.initial_water_error),max_transfer_error=self.error,
                    fractions=self.frac,order="serial",terminal_in=self.entered*self.frac[-1],
                    terminal_out=self.released*self.frac[-1],final_concentrations=self.c)
