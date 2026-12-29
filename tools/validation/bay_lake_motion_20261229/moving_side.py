"""Conservative bank filling and release, preserving every water discharge."""
from collections import deque
from dataclasses import replace

import numpy as np

ORDERS = ("mixed", "recent", "oldest")
ARMS = ["control"]+[place+"_"+order for place in ("cut", "lake", "west", "joint") for order in ORDERS]


class Side:
    """One shared volume history with distinct salt for each of its cells."""

    def __init__(self, volumes, x, order):
        self.order = order
        self.v = volumes
        self.mass = volumes[0]*x.copy()
        self.water = volumes[0]
        self.parcels = deque()
        if volumes[0]:
            self.parcels.append([volumes[0], x.copy(), 0])
        self.initial = self.mass.sum()
        self.known = self.birth = 0.
        self.entered = self.returned = self.identified = self.duration = 0.
        self.balance = self.water_error = 0.
        self.minimum = float(x.min())

    def move(self, j, volume, x):
        """Return the salt held outside the mobile part after redistribution."""
        before = self.water
        after = self.v[j]
        change = after-before
        before_mass = volume*x+self.mass
        if change > 0:
            self.entered += change
            self.mass += change*x
            if self.order == "mixed":
                self.known += change
                self.birth += change*j
            else:
                self.parcels.append([change, x.copy(), j])
        elif change < 0:
            amount = -change
            self.returned += amount
            if self.order == "mixed":
                fraction = amount/before
                moved = self.mass*fraction
                self.mass -= moved
                self.identified += self.known*fraction
                self.duration += (j*self.known-self.birth)*fraction
                self.known *= 1-fraction
                self.birth *= 1-fraction
            else:
                left = amount
                moved = np.zeros_like(x)
                side = -1 if self.order == "recent" else 0
                while left > 0 and self.parcels:
                    p = self.parcels[side]
                    take = min(p[0], left)
                    moved += take*p[1]
                    if p[2]:
                        self.identified += take
                        self.duration += (j-p[2])*take
                    left -= take
                    p[0] -= take
                    if p[0] == 0:
                        self.parcels.pop() if side else self.parcels.popleft()
                assert left < 1e-7
                self.mass -= moved
            if after == 0:
                # Empty it to machine precision using the exact remaining inventory.
                assert abs(self.mass).max() < 1e-3
                moved += self.mass
                self.mass[:] = 0.
                self.parcels.clear()
            x[:] = (volume*x+moved)/(volume+amount)
        volume -= change
        self.water = after
        self.balance = max(self.balance, float(np.max(abs((volume*x+self.mass)-before_mass))))
        self.water_error = max(self.water_error,abs(self.entered-self.returned+self.v[0]-after))
        assert volume.min()>0 and x.min()>=0 and self.mass.min()>=0
        self.minimum = min(self.minimum, x.min())
        return self.mass.sum()

    def receipt(self, count, duration, error):
        if self.order!="mixed":
            assert abs(sum(x[0] for x in self.parcels)-self.water)<1e-5
            salt=sum((p[0]*p[1] for p in self.parcels), np.zeros(count))
            assert np.allclose(salt,self.mass,rtol=1e-11,atol=1e-3)
        assert self.identified > 0 and self.identified<=self.returned+1e-5
        assert self.water_error*count < 1e-4 and error<1e-4
        return dict(cells=count, order=self.order, initial=self.v[0]*count,
                    maximum=self.v.max()*count, minimum=self.v.min()*count, final=self.water*count,
                    initial_mass=self.initial,final_mass=self.mass.sum(),entered=self.entered*count,
                    released=self.returned*count, prior_release=(self.returned-self.identified)*count,
                    new_hours=self.duration/self.identified*duration/3600,
                    max_transfer_error=self.balance, water_error=max(self.water_error*count,error),
                    minimum_ec=self.minimum)


def partition(w, g, tr, i, last, name, pool):
    assert name in ARMS and i>=300 and g.dt==300
    active=replace(w, volume=w.volume.astype(float), pool_volume=w.pool_volume.astype(float))
    places=[]
    if name!="control":
        place,order=name.split("_")
        for label,idx in (("cut",205),("lake",297),("west",None)):
            if place not in (label,"joint"):
                continue
            is_pool=idx is None
            a=pool if is_pool else g.channel_ids.index(idx)
            count=1 if is_pool else int(g.net.n[a])
            first=a if is_pool else int(g.net.first[a])
            sl=slice(first,first+count)
            v=(active.pool_volume if is_pool else active.volume)[:,a]
            total=v[i:last+1].copy()
            toe=v[i-300:i+1].min()
            if label=="cut":
                held=np.maximum(0.,total-toe)
            elif label=="lake":
                held=total*(1-1560/1900)
            else:
                held=total*1.255*(1-.3722)/2.387
            assert (held>=0).all() and (total>held).all()
            # Keep the previous side water aside until longitudinal transport
            # finishes. The mobile storage change during that step equals the
            # model's total storage change. Then charge or drain the margin.
            v[i]-=held[0]
            v[i+1:last+1]-=held[:-1]
            assert v[i:last+1].min()>0
            (tr.vp if is_pool else tr.v)[sl]-=held[0]/count
            zone=Side(held/count,(tr.cp if is_pool else tr.c)[sl],order)
            places.append([is_pool,sl,zone,count,label,total,0.,toe])
    whole=[]
    def step(r,block):
        reserve=0.
        j=r-i
        for item in places:
            is_pool,sl,zone,n,label,total,error,_=item
            x=(block.cp if is_pool else block.c)[sl]
            m=(block.vp if is_pool else block.v)[sl]
            mass=zone.move(j,m,x)
            item[6]=max(error,abs(m.sum()+n*zone.water-total[j]))
            if is_pool:
                reserve+=mass
        if j%3==0:
            whole.append((block.vp[pool]*block.cp[pool]+reserve)/w.pool_volume[r,pool])
    def finish():
        details={label:dict(zone.receipt(n,g.dt,error),prior_low=low)
                 for _,_,zone,n,label,_,error,low in places}
        assert len(whole)==(last-i)//3 and min(whole)>=0
        return details,np.asarray(whole)
    return active,step,finish
