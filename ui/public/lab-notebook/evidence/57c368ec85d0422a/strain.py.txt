"""Predict pressure and stratification internally on the earlier split route."""
import numpy as np
from circulation import Circulation


class Strain(Circulation):
    def __init__(self,left,right,weight,dx,dt,law):
        super().__init__(left,right,weight,dx,dt,"all")
        self.gate = law
        self.stirring = None
        self.stats.update(activated=0,shortened=0,smallest=1.)

    def accelerate(self,c,u):
        h,l,r = self.h,self.l,self.r
        beta = .00075/1500
        a = np.clip(self.anomaly,-c,c)
        lower = c+a
        slope = (lower[l]-lower[r])/self.length
        jump = a[l]+a[r]
        freq = np.sqrt(9.81*beta*jump/(.5*h))
        eq = np.sqrt(self.cd)*abs(u)
        if self.stirring is None:
            self.stirring = eq.copy()
        w = self.stirring
        w += (eq-w)*(-np.expm1(-self.dt*np.maximum(w,eq)/h))
        sign = self.shear*slope
        gate = {"neutral":np.zeros_like(sign,dtype=bool),"stable":sign>0,
                "opposite":sign<0,"always":np.ones_like(sign,dtype=bool)}[self.gate]
        factor = np.minimum(1.,np.divide(w,.1*h*freq,out=np.ones_like(w),where=gate&(freq>0)))
        rate = 8.*w/(15*h)*factor
        self.stats["activated"] += int(gate.sum())
        self.stats["shortened"] += int((factor<1).sum())
        self.stats["smallest"] = min(self.stats["smallest"],float(factor.min()))
        # Solve for the bottom speed, treating the sign of drag implicitly.
        inv = 1./self.dt
        z = inv+rate
        b = self.cd/h
        rhs = .25*9.81*h*beta*slope+inv*self.shear+z*u
        self.shear = 2*rhs/(z+np.sqrt(z*z+4*b*abs(rhs)))-u

def check(law, field, flowing, flipped):
    length = np.array([200., 350., 300., 450., 260.])
    a = np.array([0, 1, 1, 2, 3])
    b = np.array([1, 2, 3, 4, 4])
    weight = np.array([1., .6, .4, .6, .4])
    if flipped:
        a, b = b, a
    calc = Strain(a, b, weight, length, 300., law)
    c = field.copy()
    v = length * np.array([120., 95., 82., 27., 128.])
    start = c @ v
    for i in range(300):
        u = np.full_like(c, .65*np.sin(i*.05) if flowing else 0.)
        c = calc.step(c, v, -u if flipped else u)
        assert abs((c@v)-start) <= max(1, start)*1.e-12
        assert c.min() >= 0 and c.max() <= field.max() + 1.e-8
    if field.min() == field.max():
        np.testing.assert_allclose(c, field, atol=1.e-9, rtol=0)
    else:
        assert c[-1] > 0 and c[0] < field[0]
    return c, calc.stats


if __name__ == "__main__":
    import json
    rows = []
    fields = [np.zeros(5), np.full(5, 1500.), np.array([23000., 19000., 0., 0., 0.])]
    for mode in ("neutral","stable","opposite","always"):
        for i, x in enumerate(fields):
            for tide in (False, True):
                normal, stats = check(mode, x, tide, False)
                reversed_result, _ = check(mode, x, tide, True)
                np.testing.assert_allclose(normal, reversed_result, atol=1.e-9, rtol=0)
                rows.append(dict(law=mode, field=i, tide=tide, **stats))
    with open("strain-cell.json", "w") as f:
        json.dump(rows, f, indent=2)
        f.write("\n")
