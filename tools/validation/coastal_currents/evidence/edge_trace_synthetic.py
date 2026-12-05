"""Manufactured harmonic current to diagnose boundary-recovery oscillation."""
from pathlib import Path
from types import SimpleNamespace
import hashlib
import json
import numpy as np
from fdmr_runner.coast import match_bay_crossings


def grid(xs, ys):
    x, y = np.meshgrid(xs, ys)
    nx = len(xs)
    tri = []
    for j in range(len(ys)-1):
        for i in range(nx-1):
            a = j*nx+i
            tri.extend([[a, a+1, a+nx+1], [a, a+nx+1, a+nx]])
    return SimpleNamespace(x=x.ravel(), y=y.ravel(), tri=np.array(tri), depth=np.full(x.size, 20.))


def gradient(m, u, v):
    xy = np.c_[m.x, m.y]
    matrix = np.concatenate([np.ones((len(m.tri), 3, 1)), xy[m.tri]], axis=2)
    coefficients = np.linalg.solve(matrix, np.stack([u[m.tri], v[m.tri]], axis=-1))
    return coefficients[:, 1:, :]


out = []
width, height, amplitude = 10000., 20000., .2
k = np.pi/height
for cells_y in (8, 16, 32):
    cells_x = cells_y//2
    ys = np.linspace(0, height, cells_y+1)
    bay, coast = grid([-1000., 0.], ys), grid(np.linspace(0, width, cells_x+1), ys)
    bjoin = [[2*j+1, 2*j+3] for j in range(cells_y)]
    coast.join = np.array([[j*(cells_x+1), (j+1)*(cells_x+1)] for j in range(cells_y)])
    coast.open = coast.join+cells_x
    donor = dict(x=bay.x, y=bay.y, triangles=bay.tri, depth_m=bay.depth, join=bjoin)
    donor_u = amplitude*np.cos(k*bay.y)
    donor_v = amplitude*np.sin(k*bay.y)*np.tanh(k*width)
    raw = {0: dict(u=np.zeros(len(coast.x)), v=np.zeros(len(coast.x)), level=np.zeros(len(coast.x)))}
    source = {0: dict(u=donor_u, v=donor_v, level=np.zeros(len(bay.x)))}
    result = match_bay_crossings(donor, coast, raw, source, np.array([0]))
    u, v = result['data'][0]['u'], result['data'][0]['v']
    exact_u = amplitude*np.cos(k*coast.y)*np.cosh(k*(width-coast.x))/np.cosh(k*width)
    exact_v = amplitude*np.sin(k*coast.y)*np.sinh(k*(width-coast.x))/np.cosh(k*width)
    boundary = np.unique(coast.join)
    normal_error = u[boundary]-exact_u[boundary]
    tangent_error = v[boundary]-exact_v[boundary]
    out.append(dict(cells_y=cells_y, cells_x=cells_x,
                    vector_rmse_mps=float(np.sqrt(np.mean((u-exact_u)**2+(v-exact_v)**2))),
                    normal_join_rmse_mps=float(np.sqrt(np.mean(normal_error**2))),
                    tangential_join_rmse_mps=float(np.sqrt(np.mean(tangent_error**2))),
                    normal_checkerboard_amplitude_mps=float(abs(np.mean(normal_error*(-1.)**np.arange(len(boundary))))),
                    tangent_checkerboard_amplitude_mps=float(abs(np.mean(tangent_error*(-1.)**np.arange(len(boundary))))),
                    max_triangle_gradient_norm_per_s=float(np.linalg.norm(gradient(coast, u, v), axis=(1, 2)).max()),
                    analytic_gradient_bound_per_s=float(np.sqrt(2)*amplitude*k),
                    max_edge_flux_error_m3s=float(np.max(abs(result['after']-result['target'])))))
print(json.dumps({'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  'definition':'Uniform depth20m rectangle, zero raw current, harmonic potential with cosine normal inflow, zero shore flux, constant open-sea potential. E1 reconstruction compared with analytic divergence-free current; refinement is diagnostic, not radar/dye tuning.',
                  'results':out},indent=2))
