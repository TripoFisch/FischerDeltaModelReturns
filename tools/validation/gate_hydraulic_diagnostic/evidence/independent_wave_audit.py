"""Analytic eigenvalues, independent of the diagnostic producer and scorer."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

def cycle(radius, intervals):
    matrix = np.eye(2)
    for dt in intervals:
        # Dimensionless eta and eta_dot/omega; kick then drift.
        theta = radius * dt
        matrix = np.array([[1-theta**2, theta], [-theta, 1.]]) @ matrix
    return float(np.max(np.abs(np.linalg.eigvals(matrix))))

def schedule(duration, cap, equal):
    n = int(np.ceil(duration / cap))
    return [duration/n]*n if equal else [cap]*(n-1)+[duration-cap*(n-1)]

gravity, depth, dx, n = 9.81, 40., 125., 32
cap = .7*(dx/2)/np.sqrt(gravity*depth)
rows = []
for mode in range(1,n+1):
    omega = 2*np.sqrt(gravity*depth)/dx*np.sin(mode*np.pi/(2*n))
    rows.append({'mode': mode, 'omega_rads': float(omega),
                 'clipped_radius': cycle(omega, schedule(30.,cap,False)),
                 'equal_radius': cycle(omega, schedule(30.,cap,True))})
largest = max(rows,key=lambda row:row['clipped_radius'])
assert largest['mode'] == 27
assert abs(largest['clipped_radius']-1.0591576680622878)<1e-12
assert max(abs(row['equal_radius']-1) for row in rows)<1e-12
# A counterexample is algebraic, not another selected model experiment:
# each kick/drift matrix with theta below2 is stable; their product needn't be.
counterexample = {'omega':1., 'steps':[1.,1.9],
                  'individual_radii':[cycle(1.,[h]) for h in [1.,1.9]],
                  'product_radius':cycle(1.,[1.,1.9])}
assert counterexample['product_radius']>1.5
result = {'created_at': datetime.now(timezone.utc).isoformat(),
          'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
          'classification':'independent algebra audit; not a new native simulation or observation comparison',
          'formula':'Dirichlet cell-centered eigenfrequencies 2*sqrt(gH)/dx*sin(m*pi/(2N)); pressure kick then continuity drift',
          'native_limit_s':float(cap),'maximum':largest,'all_modes':rows,
          'unequal_step_counterexample':counterexample,
          'decision':'Confirms exposed mode prediction. Equal partition is not an arbitrary-variable-step stability theorem.'}
destination=Path(__file__).with_name('independent-wave-audit.json')
with destination.open('x',encoding='utf-8') as stream:
    json.dump(result,stream,indent=2,allow_nan=False)
print(json.dumps({key:result[key] for key in ['created_at','maximum','unequal_step_counterexample']}))
