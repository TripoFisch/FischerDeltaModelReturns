"""Independent P1-gradient and seam-curvature audit of matched coast FDFs."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import fdmr_py


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(folder):
    result = {}
    hashes = {}
    for path in sorted(folder.glob('*.fdf')):
        reach, dims, n, layers, steps, start, dt, fields = fdmr_py.read_field_file(str(path))
        assert dims == 2 and layers == 1
        fields = {key: np.asarray(v, dtype=float).reshape(steps, n) for key, _, v in fields if key in ('u', 'v', 'level')}
        assert set(fields) == {'u', 'v', 'level'}
        for i in range(steps):
            t = start+i*dt
            assert t not in result
            result[t] = np.stack([fields[k][i] for k in ('u', 'v', 'level')])
        hashes[str(path)] = sha(path)
    times = sorted(result)
    assert len(times) == 337 and np.all(np.diff(times) == 3600)
    values = np.stack([result[t] for t in times])
    assert np.isfinite(values).all()
    return np.asarray(times), values, hashes


def summary(values):
    return dict(max=float(np.max(values)), rms=float(np.sqrt(np.mean(values**2))),
                p95=float(np.quantile(values, .95)), p99=float(np.quantile(values, .99)))


parser = argparse.ArgumentParser()
parser.add_argument('branches', type=Path)
parser.add_argument('geometry', type=Path)
args = parser.parse_args()
g = json.loads(args.geometry.read_text())
xy = np.c_[g['x'], g['y']]
tri = np.asarray(g['triangles'], int)
matrix = np.concatenate([np.ones((len(tri), 3, 1)), xy[tri]], axis=2)
grad = np.linalg.inv(matrix)[:, 1:, :]
join = np.asarray(g['edges']['bay'], int)
seam_nodes = np.unique(join)
seam_tri = np.isin(tri, seam_nodes).any(axis=1)
neighbours = {}
for a, b in join:
    neighbours.setdefault(a, []).append(b)
    neighbours.setdefault(b, []).append(a)
centres = []
ends = []
weights = []
for node, ns in sorted(neighbours.items()):
    if len(ns) != 2:
        continue
    a, b = ns
    la, lb = np.linalg.norm(xy[[a, b]]-xy[node], axis=1)
    centres.append(node); ends.append([a, b]); weights.append([lb/(la+lb), la/(la+lb)])
centres, ends, weights = np.asarray(centres), np.asarray(ends), np.asarray(weights)
held = {}
result = {}
for name in ('control', 'E1'):
    times, water, hashes = read(args.branches/name/'coast')
    held[name] = (times, water)
    gradients = np.einsum('tji,hcti->htcj', grad, water[:, :2, tri])
    # h=time,t=triangle,c=component,j=spatial derivative
    norm = np.linalg.norm(gradients, axis=(2, 3))
    speed = np.hypot(water[:, 0], water[:, 1])
    local_mean = (water[:, :2, ends]*weights[None, None]).sum(axis=-1)
    curvature = np.linalg.norm(water[:, :2, centres]-local_mean, axis=1)
    worst = np.unravel_index(np.argmax(norm), norm.shape)
    result[name] = dict(max_speed_mps=summary(speed), triangle_gradient_per_s=summary(norm),
                        seam_triangle_gradient_per_s=summary(norm[:, seam_tri]),
                        interior_triangle_gradient_per_s=summary(norm[:, ~seam_tri]),
                        seam_vector_curvature_residual_mps=summary(curvature),
                        worst_gradient=dict(time=int(times[worst[0]]), triangle=int(worst[1]),
                                            centroid_xy=xy[tri[worst[1]]].mean(axis=0).tolist(),
                                            touches_seam=bool(seam_tri[worst[1]])),
                        field_hashes=hashes)
assert np.array_equal(held['control'][0], held['E1'][0])
assert np.array_equal(held['control'][1][:, 2], held['E1'][1][:, 2])
delta = held['E1'][1][:, :2]-held['control'][1][:, :2]
increment = np.linalg.norm(delta, axis=1)
bay_path = args.branches/'control/geometry/bay.json'
bay = json.loads(bay_path.read_text())
bt, bw, bay_hashes = read(args.branches/'control/bay')
assert np.array_equal(bt, held['control'][0])
bxy = np.c_[bay['x'], bay['y']]
lookup = {tuple(point): i for i, point in enumerate(bxy)}
be = np.array([[lookup[tuple(xy[a])], lookup[tuple(xy[b])]] for a, b in join])
owners = {}
for a, b, c in bay['triangles']:
    for p, q, other in ((a, b, c), (b, c, a), (c, a, b)):
        owners.setdefault(tuple(sorted((p, q))), []).append(other)
side = bxy[be[:, 1]]-bxy[be[:, 0]]
length = np.linalg.norm(side, axis=1)
normal = np.c_[side[:, 1], -side[:, 0]]/length[:, None]
for j, (a, b) in enumerate(be):
    opposite, = owners[tuple(sorted((int(a), int(b))))]
    if np.dot(normal[j], bxy[opposite]-bxy[a]) > 0:
        normal[j] *= -1
tangent = np.c_[-normal[:, 1], normal[:, 0]]
bay_velocity = bw[:, :2, be].mean(axis=-1).transpose(0, 2, 1)
bay_normal = np.sum(bay_velocity*normal, axis=2)
bay_depth = np.asarray(bay['depth_m'])[be].mean(axis=-1)+bw[:, 2, be].mean(axis=-1)
source_eligible = abs(bay_normal) > .02
component = {}
branch_normal = {}
for name, (_, water) in held.items():
    velocity = water[:, :2, join].mean(axis=-1).transpose(0, 2, 1)
    difference = velocity-bay_velocity
    normal_speed = np.sum(velocity*normal, axis=2)
    branch_normal[name] = normal_speed
    depth = np.asarray(g['depth_m'])[join].mean(axis=-1)+water[:, 2, join].mean(axis=-1)
    flux_error = length*(normal_speed*np.maximum(depth, 0)-bay_normal*np.maximum(bay_depth, 0))
    component[name] = dict(normal_jump_mps=summary(abs(np.sum(difference*normal, axis=2))),
                           tangent_jump_mps=summary(abs(np.sum(difference*tangent, axis=2))),
                           local_discharge_error_m3s=summary(abs(flux_error)),
                           source_normal_above_002_edge_hours=int(source_eligible.sum()),
                           opposite_normal_on_fixed_source_mask=int(((normal_speed*bay_normal < 0) & source_eligible).sum()))
baseline_both_strong = source_eligible & (abs(branch_normal['control']) > .02)
cohort = {'fixed_Bay_normal_gt_002': source_eligible,
          'fixed_baseline_Bay_and_coast_normal_gt_002': baseline_both_strong}
cohort_summary = {name: {'edge_hours': int(mask.sum()),
                         'opposite': {branch: int(((speed*bay_normal < 0) & mask).sum())
                                      for branch, speed in branch_normal.items()}}
                  for name, mask in cohort.items()}
speed_ratio = result['E1']['max_speed_mps']['max']/result['control']['max_speed_mps']['max']
gradient_ratio = result['E1']['triangle_gradient_per_s']['max']/result['control']['triangle_gradient_per_s']['max']
receipt = dict(audit_source_sha256=sha(Path(__file__)), geometry_sha256=sha(args.geometry),
               operators='Exact affine/P1 triangle velocity gradient, Frobenius norm (s^-1). Seam curvature residual is nodal vector minus arclength-linear neighbour mean (m/s), a roughness diagnostic, not an observed error.',
               common_hours=337, common_level_exact=True, branches=result,
               shared_edge_components=component, bay_geometry_sha256=sha(bay_path), bay_field_hashes=bay_hashes,
               fixed_normal_sign_cohorts=cohort_summary,
               increment_speed_mps=summary(increment), speed_ratio=speed_ratio,
               gradient_ratio=gradient_ratio, declared_maximum_factor=2.,
               engineering_gate_passed=speed_ratio <= 2 and gradient_ratio <= 2)
print(json.dumps(receipt, indent=2))
