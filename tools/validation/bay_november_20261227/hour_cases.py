"""Test the proposed hourly operator at the observation cutoff."""
import numpy as np
from hourly import Hourly, paired_hours


def check():
    end=300
    t=np.arange(0,313)
    truth=150+20*np.sin(t*np.pi/75)
    observations=np.where(t>end,1e8,truth)
    for mask,expected in [
        (t%3==0,100), (t%12==0,25), (t%12==7,25), (t>300,0),
        ((t>=1)&(t<=120),120), ((t>=1)&(t<=144),144),
    ]:
        m,o,n=paired_hours(t[mask],truth[mask],observations[mask],end,300,12)
        assert n==expected
        assert np.array_equal(m,o)
        assert len(o)=={100:25,25:25,0:0,120:10,144:12}[n]
        if n==25:
            assert abs(o.mean()-150)<1e-9
    # Same clock and same physical load. A completely separate instrument can
    # report more frequently without changing this gauge's expected support.
    obj=object.__new__(Hourly)
    obj.window=300
    obj.points=[("uniform",),("regular",),("cluster",),("empty",),("offset",)]
    obj.min_share=0.5
    obj.max_innovation=np.log(3.)
    obj.base=0.
    obj.space="log"
    obj.observed=np.column_stack([np.where(valid,observations,np.nan)
        for valid in (t%3==0,t%12==0,t<=120,t<0,t%12==7)])
    obj.model={int(k):np.full(5,truth[k]) for k in t}
    inc,rows=obj.innovations(end)
    assert np.allclose(inc[[0,1,4]],0) and np.isnan(inc[[2,3]]).all()
    assert [row["occupied_hours"] for row in rows]==[25,25,10,0,25]
    obj.observed[:,0]=np.nan
    new,_=obj.innovations(end)
    assert np.allclose(new[1:],inc[1:],equal_nan=True)
    obj.observed[end+1:,1:]=0.
    assert np.allclose(obj.innovations(end)[0],new,equal_nan=True)


if __name__=="__main__":
    check()
    print("Hourly support and measurement cutoff verified")
