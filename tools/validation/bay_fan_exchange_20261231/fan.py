"""Quadratic streamfunctions shared between adjacent mesh cells.

The local unknown is a streamfunction in cubic metres per second. Its
clockwise-rotated gradient adds a horizontal transport in square metres per
second. Adjacent cells share the polynomial along each common edge.
"""
from collections import defaultdict

import numpy as np


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def edge(a, b):
    return tuple(sorted((int(a), int(b))))


def topology(tri):
    owners = defaultdict(list)
    for i, t in enumerate(tri):
        for j in range(3):
            owners[edge(t[j], t[(j+1)%3])].append(i)
    require(all(len(v) <= 2 for v in owners.values()), "nonmanifold edge")
    return owners


def component(tri, seed, valid):
    """Refuse patches connected only by a corner or an unsupported triangle."""
    if seed not in valid:
        return []
    linked = {seed}
    pairs = [set(seq) for seq in topology(tri).values() if len(seq) == 2]
    while True:
        extra = {i for ends in pairs if linked & ends for i in ends if i in valid}
        if extra <= linked:
            return sorted(linked)
        linked.update(extra)


def gradient(xy, lam):
    """All six local shape gradients at the supplied barycentric coordinates."""
    dl = np.linalg.inv(np.column_stack((np.ones(3),xy)))[1:].T
    first = (4*lam-1)[:,:,None] * dl
    second = 4 * (lam[:,:,None] * np.roll(dl,-1,axis=0)
                  + np.roll(lam,-1,axis=1)[:,:,None] * dl)
    return np.concatenate([first,second],axis=1)[:,:,::-1] * [1.,-1.]


class Space:
    def __init__(self, tri, positions, free_vertices):
        self.tri = tri
        self.xy = positions
        self.edges = topology(tri)
        interior = [e for e,v in self.edges.items() if len(v)==2]
        require(interior, "no internal sides")
        fixed = {v for e,c in self.edges.items() if len(c)==1 for v in e}
        vertices = sorted(set(tri.ravel())-fixed)
        self.nfree = len(vertices)
        if free_vertices:
            require(vertices, "no interior vertices")
        self.ids = {k:i for i,k in enumerate(interior + (vertices if free_vertices else []))}
        self.size = len(self.ids)
        self.maps = []
        for t in tri:
            local = list(t) + [edge(t[j], t[(j+1)%3]) for j in range(3)]
            m = np.zeros((6,self.size))
            for j,k in enumerate(local):
                if k in self.ids:
                    m[j,self.ids[k]] = 1.
            self.maps.append(m)

    def basis(self, i, lam):
        return np.einsum("nkd,km->nmd", gradient(self.xy[self.tri[i]],lam), self.maps[i])

    def check(self, coefficients):
        """Calculate normal components independently of the fitting matrices."""
        residual = np.zeros((len(coefficients),len(self.tri)))
        jump = closed = exchange = delta = 0.
        for (a,b), cells in self.edges.items():
            length = float(np.linalg.norm(self.xy[b]-self.xy[a]))
            tangent = (self.xy[b]-self.xy[a])/length
            normal = np.array([tangent[1],-tangent[0]])
            previous = None
            for i in cells:
                t = self.tri[i]
                lam = np.zeros((3,3))
                lam[:,list(t).index(a)] = [1.,.5,0.]
                lam[:,list(t).index(b)] = [0.,.5,1.]
                speed = coefficients @ (self.basis(i,lam)@normal).T
                if len(cells)==1:
                    closed = max(closed,float(np.abs(speed).max()))
                else:
                    exchange = max(exchange,float(np.abs(speed[:,1]).max()*length))
                if previous is not None:
                    jump = max(jump,float(np.abs(previous-speed).max()))
                previous = speed
                # Integrating a linear normal velocity is exact at the midpoint.
                flux = length*speed[:,1]
                def val(k):
                    return coefficients[:,self.ids[k]] if k in self.ids else 0.
                delta = max(delta,float(np.abs(flux-(val(b)-val(a))).max()))
                third, = [v for v in t if v not in (a,b)]
                position = np.sign((self.xy[third]-self.xy[a])@normal)
                require(position != 0, "zero-area triangle")
                residual[:,i] -= position*flux
        storage = float(np.abs(residual).max())
        require(max(jump,closed)<1.e-9 and max(storage,delta)<1.e-8, "transport failed")
        return dict(jump_m2s=jump, exterior_m2s=closed, balance_m3s=storage,
                    internal_m3s=exchange, integral_check_m3s=delta)

    def fit(self, lam, weight, bed, z, height, velocity):
        """Project a survey preference onto physically admissible transports."""
        ref = (z[self.tri] @ lam.T)
        xs = self.xy[self.tri]
        area = .5*np.abs(np.linalg.det(xs[:,1:]-xs[:,:1]))
        require(np.min(area)>0 and np.min(ref)>0 and np.min(height)>0, "dry or degenerate geometry")
        valid = np.isfinite(bed)
        require(np.min(valid @ weight) >= .95, "survey coverage")
        ratio = np.zeros_like(ref)
        ratio[valid] = np.sqrt(np.maximum(0.,bed[valid])/ref[valid])
        scale = np.average(ratio[valid],weights=(area[:,None]*weight*ref)[valid])
        require(scale>0., "dry survey")
        target = np.where(valid,ratio/scale-1.,0.)
        gram = np.zeros((self.size,self.size))
        rhs = np.zeros((len(height),self.size))
        for i,t in enumerate(self.tri):
            basis = self.basis(i,lam)
            measure = weight * area[i]/ref[i]
            gram += np.einsum("nkd,nmd,n->km",basis,basis,measure,optimize=True)
            # Local nodal depth times linear velocity is quadratic.
            op = np.einsum("nkd,n,ni,nj->kijd",basis,measure*target[i],lam,lam,optimize=True)
            products = height[:,t,None,None]*velocity[:,None,t,:]
            rhs += products.reshape(len(height),-1) @ op.reshape(self.size,-1).T
        solution = np.linalg.solve(gram,rhs.T).T
        require(np.isfinite(solution).all(), "nonfinite streamfunction")
        return solution, area


def relax(instantaneous, tri, area, height, velocity, dt):
    """One scalar adjustment clock per patch preserves its boundary condition."""
    h = height[:,tri].mean(axis=2)
    volume = area*h
    speed = np.linalg.norm(velocity[:,tri],axis=3).mean(axis=2)
    H = volume.sum(axis=1)/area.sum()
    U = (volume*speed).sum(axis=1)/volume.sum(axis=1)
    cd = (.4/((1+.001/H)*np.log1p(H/.001)-1))**2
    fraction = -np.expm1(-dt*2*cd*U/H)
    result = np.zeros_like(instantaneous)
    for k in range(1,len(result)):
        result[k] = result[k-1]+fraction[k]*(instantaneous[k]-result[k-1])
    return result
