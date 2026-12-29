"""Move lower and upper salinity anomalies, conserving the original mean."""
import numpy as np


class Drift:
    def __init__(self, net, cells, passage):
        self.passage = passage
        self.ch = ch = np.unique(net.channel_of[cells])
        self.nc = len(cells)
        assert np.array_equal(cells,np.concatenate(
            [np.arange(net.first[j],net.last[j]+1) for j in ch]))
        self.cells = cells
        self.ends = np.searchsorted(cells,np.r_[net.first[ch],net.last[ch]])
        _,self.nodes = np.unique(np.r_[net.up[ch],net.down[ch]],return_inverse=True)
        keep = np.isin(net.face_channel,ch)
        self.left = np.searchsorted(cells,net.face_left[keep])
        self.right = self.left+1
        assert np.array_equal(cells[self.right],net.face_right[keep])
        self.f = np.searchsorted(ch,net.face_channel[keep])
        self.frac = net.face_fraction[keep]
        self.stats = dict(loss=0.,defect=0.,subcycles=0,limit=0.,mismatch=0.)

    def move(self,gap,v0,v1,q,dt):
        # Each unit of lower anomaly has an identical upper deficit.
        # Only the tracer concentration contrast travels in this calculation.
        l,r = self.left,self.right
        qu,qd = q[self.ch].T.astype(float)
        face = qu[self.f]+(qd-qu)[self.f]*self.frac
        outlet = np.r_[-qu,qd]
        out = np.maximum(outlet,0.)
        into = np.maximum(-outlet,0.)
        b = self.nodes
        incoming = np.bincount(b,out)
        demand = np.bincount(b,into)
        donor = np.where(face>0,l,r)
        flow = np.bincount(donor,abs(face),self.nc)+np.bincount(self.ends,out,self.nc)
        assert np.all(v0>0) and np.all(v1>0)
        peak = float((flow*dt/np.minimum(v0,v1)).max())
        steps = max(1,int(np.ceil(peak/.8)))
        h = dt/steps
        record = self.stats
        record["subcycles"] = max(record["subcycles"],steps)
        record["limit"] = max(record["limit"],peak/steps)
        discrepancy = dt*(np.bincount(r,face,self.nc)-np.bincount(l,face,self.nc)
                          -np.bincount(self.ends,outlet,self.nc))-(v1-v0)
        record["mismatch"] = max(record["mismatch"],float((abs(discrepancy)/v0).max()))
        assert gap.min()>=0
        salt = gap*v0
        for j in range(steps):
            d = salt/(v0+(v1-v0)*(j/steps))
            df = face*d[donor]
            exit_flux = d[self.ends]*out
            source = np.bincount(b,exit_flux)
            if self.passage:
                # Blend branch inputs in each layer, assuming unmatched incoming
                # volume has no stratification. Excess outgoing contrast mixes.
                div = np.maximum(demand,incoming)
                node = np.divide(source,div,out=np.zeros_like(div),where=div>0)
            else:
                node = np.zeros_like(source)
            loss = h*float((source-node*demand).sum())
            previous = salt.sum()
            salt += h*(np.bincount(r,df,self.nc)-np.bincount(l,df,self.nc)
                       +np.bincount(self.ends,node[b]*into-exit_flux,self.nc))
            err = float(abs(salt.sum()+loss-previous)/max(1.,previous))
            assert err<1.e-12 and salt.min()>=-1.e-10
            record["loss"] += loss
            record["defect"] = max(record["defect"],err)
        return np.maximum(salt/v1,0.)


def test():
    from types import SimpleNamespace
    net = SimpleNamespace(channel_of=np.repeat(np.arange(3),2),
                          first=np.array([0,2,4]),last=np.array([1,3,5]),
                          up=np.array([0,1,1]),down=np.array([1,2,3]),
                          face_channel=np.arange(3),face_left=np.array([0,2,4]),
                          face_right=np.array([1,3,5]),face_fraction=np.full(3,.5))
    for passage in [True,False]:
        op = Drift(net,np.arange(6),passage)
        v = np.full(6,10.)
        pulse = np.array([1.,0.,0.,0.,0.,0.])
        q = np.repeat(np.array([5.,3.,2.])[:,None],2,axis=1)
        a = op.move(pulse,v,v,q,1.)
        np.testing.assert_allclose(a,[.5,.5,0.,0.,0.,0.])
        b = op.move(a,v,v,q,1.)
        np.testing.assert_allclose(b,[.25,.5,.15*passage,0.,.1*passage,0.])
        c = op.move(b,v,v,-q,1.)
        np.testing.assert_allclose(c,[.375,.25+.065*passage,.105*passage,0.,.08*passage,0.])
        np.testing.assert_allclose(op.move(pulse,v,v*1.5,np.zeros_like(q),1.),pulse/1.5)
        assert op.move(pulse,v,v,q,4.).min()>=0 and op.stats["subcycles"]==3


if __name__=="__main__":
    test()
