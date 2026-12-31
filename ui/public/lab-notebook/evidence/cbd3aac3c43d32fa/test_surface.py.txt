"""Check known masks, connectivity, calibration and unknown-pixel handling first."""
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np

from surface import count, path_exists, aggregate, geometry, OFFSETS, maps, digest


def check():
    good = np.ones((5,5),bool)
    wet = np.eye(5,dtype=bool)
    assert count(good,good,wet,20)["hectares"]==.2
    a,b = good.copy(), good.copy()
    a[1:] = False
    b[:-1] = False
    assert not path_exists(wet,a,b,False) and path_exists(wet,a,b,True)
    wet[:,2] = True
    assert path_exists(wet,a,b,False)
    valid = good.copy()
    valid[:2] = False
    result = count(good,valid,valid&wet,20)
    assert not result["covered"] and np.isclose(result["high"]-result["low"],.4)
    rows = [dict(period="prior",method="green",translation="fixed",site="north",use=u,water=x)
            for x,u in ((10,True),(8,True),(100,False))]
    stats = next(aggregate(rows,("water",)))
    assert stats["water"]==9. and stats["eligible"] and stats["usable"]==2
    for size in (10,20):
        for placement in OFFSETS:
            fields,gates = geometry(size,placement)
            assert len(fields)==4 and len(gates)==4
            assert all((x&y).sum()==0 for k,x in fields.items() for j,y in fields.items() if k!=j)
    packet = dict(scl=np.array([[6,4],[9,3]],np.uint8),
                  green=np.array([[1400,1200,0,1000]]*4,np.uint16),
                  nir=np.array([[1100,1150,1200,1001]]*4,np.uint16))
    receipt = dict(assets={k:dict(hash=digest(x.tobytes()),metadata=dict(scale=.0001,offset=-.1,nodata=0))
                           for k,x in packet.items()})
    with TemporaryDirectory() as root:
        path = Path(root)/"test.npz"
        np.savez(path,**packet)
        records = list(maps(path,receipt))
        assert [p[3].sum() for p in records]==[1,4,2]
        assert [p[2].sum() for p in records]==[2,6,6]
    print("Synthetic cloud masking, offset, path and coverage checks passed.")


if __name__=="__main__":
    check()
