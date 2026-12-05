"""Independent Cartesian checks of the rational Bernstein bound used by P3.

For positive Bernstein coefficients d_i of D and vector coefficients n_i of N,
N/D is a convex combination of n_i/d_i with weights B_i*d_i/D. Therefore bounds
on all coefficient-vector norms imply a bound everywhere on the triangle.
This is sufficient, not necessary: failure of this certificate is not proof
that the continuous field exceeds the limit. No conic solver is imported here.
"""
import numpy as np

NODES = np.array([[0., 0.], [1., 0.], [0., 1.], [.5, 0.], [.5, .5], [0., .5]])


def to_bernstein(point_values):
    """Quadratic values at vertices then01,12,20 midpoints -> Bernstein."""
    v = np.asarray(point_values, float)
    return np.concatenate((v[:3], np.array([
        2*v[3] - (v[0]+v[1])/2,
        2*v[4] - (v[1]+v[2])/2,
        2*v[5] - (v[2]+v[0])/2])))


def basis(points):
    x, y = np.asarray(points, float).T
    a, b, c = 1-x-y, x, y
    return np.column_stack((a*a, b*b, c*c, 2*a*b, 2*b*c, 2*c*a))


def carrier(points, polynomial, h0, grad_h, u0, grad_u):
    """Direct cubic Cartesian ψ differentiation; q=(ψ_y,-ψ_x)."""
    xy = np.asarray(points)
    x, y = xy.T
    c = np.asarray(polynomial)
    psi_x = c[1]+2*c[3]*x+c[4]*y+3*c[6]*x*x+2*c[7]*x*y+c[8]*y*y
    psi_y = c[2]+c[4]*x+2*c[5]*y+c[7]*x*x+2*c[8]*x*y+3*c[9]*y*y
    psi_xx = 2*c[3]+6*c[6]*x+2*c[7]*y
    psi_xy = c[4]+2*c[7]*x+2*c[8]*y
    psi_yy = 2*c[5]+2*c[8]*x+6*c[9]*y
    q = np.column_stack((psi_y, -psi_x))
    dq = np.stack((np.column_stack((psi_xy, psi_yy)),
                   np.column_stack((-psi_xx, -psi_xy))), axis=1)
    h = h0+xy@np.asarray(grad_h)
    u = np.asarray(u0)+xy@np.asarray(grad_u).T
    velocity_numerator = u*h[:, None]+q
    gradient_numerator = (np.asarray(grad_u)*h[:, None, None]**2
                          + dq*h[:, None, None]-q[:, :, None]*np.asarray(grad_h))
    return h, velocity_numerator, gradient_numerator, dq


def verify(seed=18437, points=10001):
    rng = np.random.default_rng(seed)
    # Fixed manufactured support, not a source-field optimization.
    polynomial = rng.normal(size=10)
    h0, grad_h = 1., np.array([1., 3.])
    u0, grad_u = rng.normal(size=2), rng.normal(size=(2, 2))
    nodal_h, vn, gn, dq = carrier(NODES, polynomial, h0, grad_h, u0, grad_u)
    vel, grad = to_bernstein(vn), to_bernstein(gn)
    hd, h2d = to_bernstein(nodal_h), to_bernstein(nodal_h**2)
    np.testing.assert_allclose(hd, [1, 2, 4, 1.5, 3, 2.5], atol=1e-14)
    np.testing.assert_allclose(h2d, [1, 4, 16, 2, 8, 4], atol=1e-14)
    assert np.min(hd) > 0 and np.min(h2d) > 0
    bary = rng.dirichlet(np.ones(3), points)
    xy = bary[:, 1:]
    h, direct_vn, direct_gn, direct_dq = carrier(xy, polynomial, h0, grad_h, u0, grad_u)
    b = basis(xy)
    np.testing.assert_allclose(b@vel, direct_vn, rtol=1e-12, atol=1e-12)
    np.testing.assert_allclose(np.einsum("ni,ijk->njk", b, grad), direct_gn, rtol=1e-12, atol=1e-12)
    np.testing.assert_allclose(b@hd, h, atol=1e-13)
    np.testing.assert_allclose(b@h2d, h*h, atol=1e-13)
    weights_v, weights_g = b*hd/h[:, None], b*h2d/(h*h)[:, None]
    assert min(weights_v.min(), weights_g.min()) >= 0
    np.testing.assert_allclose(weights_v.sum(axis=1), 1, atol=1e-13)
    np.testing.assert_allclose(weights_g.sum(axis=1), 1, atol=1e-13)
    velocity = direct_vn/h[:, None]
    gradient = direct_gn/h[:, None, None]**2
    np.testing.assert_allclose(weights_v@(vel/hd[:, None]), velocity, atol=1e-12)
    np.testing.assert_allclose(np.einsum("ni,ijk->njk", weights_g, grad/h2d[:, None, None]), gradient, atol=1e-12)
    vbound = np.linalg.norm(vel/hd[:, None], axis=1).max()
    gbound = np.linalg.norm(grad/h2d[:, None, None], axis=(1, 2)).max()
    assert np.linalg.norm(velocity, axis=1).max() <= vbound*(1+1e-13)
    assert np.linalg.norm(gradient, axis=(1, 2)).max() <= gbound*(1+1e-13)
    np.testing.assert_array_equal(np.trace(dq, axis1=1, axis2=2), 0)
    np.testing.assert_array_equal(np.trace(direct_dq, axis1=1, axis2=2), 0)
    # The independently differentiated numerical gradient checks component order.
    eps = 1e-6
    for axis in range(2):
        offset = np.eye(2)[axis]*eps
        hp, vp, _, _ = carrier(xy+offset, polynomial, h0, grad_h, u0, grad_u)
        hm, vm, _, _ = carrier(xy-offset, polynomial, h0, grad_h, u0, grad_u)
        numerical = (vp/hp[:, None]-vm/hm[:, None])/(2*eps)
        np.testing.assert_allclose(numerical, gradient[:, :, axis], atol=1e-8, rtol=1e-6)
    return {"points": points, "seed": seed, "speed_bound": float(vbound),
            "gradient_bound": float(gbound), "positive_rational_weights": True,
            "zero_added_divergence": True}


def verify_edge_moments():
    # ψ(s)=a(1-s)^3+3c1(1-s)^2s+3c2(1-s)s²+b s³.
    a, c1, c2, b = 2., -3., 1.5, 7.
    x, w = np.polynomial.legendre.leggauss(5)
    s, w = (x+1)/2, w/2
    derivative = 3*((c1-a)*(1-s)**2+2*(c2-c1)*(1-s)*s+(b-c2)*s*s)
    for sign in (-1, 1):
        np.testing.assert_allclose(sign*np.dot(w, derivative), sign*(b-a), atol=1e-13)
        np.testing.assert_allclose(sign*np.dot(w, (2*s-1)*derivative), sign*(a+b-c1-c2)/2, atol=1e-13)


if __name__ == "__main__":
    import json
    verify_edge_moments()
    print(json.dumps(verify(), indent=2))
