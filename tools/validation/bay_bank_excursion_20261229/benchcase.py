"""Check the integration against analytically solvable banks in native scratch."""
import numpy as np

from section_trial import integrate, amount


def quadratic():
    # A bank of width 10 + 2h yields area A = 10h + h^2.
    # Only h^2 is above new ground. Use width as a function of A.
    errors=[]
    for n in (128,256,512):
        area=np.linspace(0.,39.,n+1)
        depth=np.sqrt(25+area)-5
        bank=integrate(np.sqrt(100.+4.*area),area[1])
        err=abs(depth**2-bank).max()
        errors.append(err)
        assert err<.001
        assert np.max(abs(integrate(area*0.+10.,area[1])))==0.
        assert np.max(abs(integrate(20-area*.1,area[1])))==0.
        assert np.all(np.diff(bank)>=0) and (bank<=area).all()
        target=np.array([0.,10.,49.,58.])
        curve=(area+10.,bank/2,bank)
        capped=amount(curve,target,"surface_2")
        extended=amount(curve,target,"surface_3")
        assert capped[0]==capped[1]==0 and capped[2]==capped[3]==bank[-1]
        assert bank[-1]<extended[-1]<bank[-1]+9.
        np.testing.assert_allclose(amount(curve,target,"surface_1"),capped/2)
    assert errors[2]<errors[1]/3.9 and errors[1]<errors[0]/3.9
    print("analytical maximum error by grid",errors)


if __name__=="__main__":
    quadratic()
