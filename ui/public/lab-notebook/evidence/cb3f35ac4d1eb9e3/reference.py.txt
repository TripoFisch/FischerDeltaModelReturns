"""Independent exact linear references, unavailable to the controller."""
import numpy as np
from scipy.linalg import eigh, expm


def coefficients(dec):
    m, a, d = [np.asarray(dec[k]) for k in ('storage_m2', 'area_m2', 'distance_m')]
    n, f = len(m), len(a)
    b = np.zeros((f, n+dec['external_nodes']))
    for j, (src, dst) in enumerate(dec['edges']):
        b[j, src] -= 1; b[j, dst] += 1
    return m, a, d, b[:, :n], b[:, n:]


def exact(dec, eta, u, times):
    m, a, d, b, e = coefficients(dec); g = dec['gravity']
    n, f = len(m), len(a)
    if dec['forcing'] != 'zero':
        matrix = np.zeros((n+f+4, n+f+4))
        matrix[:n, n:n+f] = b.T*a/m[:, None]
        matrix[n:n+f, :n] = -g*b/d[:, None]
        matrix[n:n+f, n+f] = -g/d*e[:, 0]*1e-4
        matrix[7, n+f+3] = .01/m[7]
        for j, period in ((n+f, 300), (n+f+2, 200)):
            matrix[j, j+1] = 2*np.pi/period; matrix[j+1, j] = -2*np.pi/period
        initial = np.r_[eta, u, 0., 1., 0., 1.]
        states = np.array([(expm(matrix*t)@initial)[:n+f] for t in times])
        return states[:, :n], states[:, n:]
    root = np.sqrt(m)
    eigen, vectors = eigh(g*(b/root).T@((a/d)[:, None]*(b/root)))
    scale = max(np.max(eigen), 1.)
    if np.min(eigen) < -1e-12*scale:
        raise ValueError('negative normal-mode frequency')
    eigen[np.abs(eigen) < 1e-12*scale] = 0
    omega = np.sqrt(eigen)
    position = vectors.T@(root*eta)
    derivative = vectors.T@((b.T@(a*u))/root)
    angle = times[:, None]*omega
    st = np.sinc(angle/np.pi)*times[:, None]
    ct = .5*(np.sinc(angle/(2*np.pi))*times[:, None])**2
    levels = ((np.cos(angle)*position+st*derivative)@vectors.T)/root
    integral = ((st*position+ct*derivative)@vectors.T)/root
    return levels, u-g/d*(integral@b.T)
