# When can an upper current run over slower water?

29 December 2026 UTC. The [source audit](vegetation-source.md)
shows how to identify 48 Dutch cylinder conditions and two
conflicting velocity reports. The measurements are known.
A sizeable error here challenges a mechanism. Small error
does not prove a deployable drag law. Effects of natural
leaves, bending and long tidal storage are outside the Dutch
test. There is no protected field or forecast period here.

## Inputs and controls

Use workbook depth h, dimensionless slope S, independently
published width W = 3 m, diameter D = 0.008 m, and the
six density m and stem height k combinations resolved by
the two geometric indicators. Keep the exact velocities U
as the sole outcomes. The archived Q is redundant with U
and cannot drive any calculation. Keep all 48 and separately
report the 46 consistent with the earlier Baptist table.
No coefficient may use a target velocity. Surface slope may
already be linked to velocity in the original research.

Use g = 9.80665 m/s². Our starting comparison is the two endpoint
Manning coefficients 0.035 and 0.0675 from the
[Bradmoor hypotheses](water45.py) plus the interior
value 0.050, with either h or rectangular
hydraulic radius. Also report simple fluid over a bare bed
with the smooth-channel reference n = 0.012. These are
analytical steady laws, not fresh runs of the bay solver.
Use 2.3 mm equivalent sand roughness from the Dutch independent
bed tests and C_D = 1 as in the
[Huthoff source](https://ris.utwente.nl/ws/files/6086408/thesis_Huthoff.pdf#page=75).
Do not use tabulated drag coefficients from each individual run.

## Conventional alternatives

1. Combine bottom friction f = (k_s / h)^(1/3) / 64 with
   0.5 C_D m D min(h,k) in a single equilibrium drag force.
   Balance against g h S. This represents the entire depth
   moving together.
2. Allow the upper layer to move additionally at the shear
   velocity times log(h / k) / 0.4 over a moving canopy.
   This is the standard logarithmic added surface term in a
   Baptist-type comparison. Repeat with that term weighted by
   the fraction of the water above the canopy.
3. Report Huthoff's two-layer scaling from equations 4.11, 4.12
   and 4.25 and table 4.1 separately. Use stem clear spacing
   1 / sqrt(m) - D and the published exponent parameter 5.
   This is an **in-sample** comparator because the source
   selected the relation using these same experiments. Retain
   both positive and negative differences from that benchmark.

## Higher-risk alternative

Resolve a vertical momentum balance instead of assigning
extra velocity from stem height. With positive flow, solve

    d(tau)/dz = 0.5 C_D m D I(z<k) u |u| - g S
    tau = (nu + l² |du/dz|) du/dz

for kinematic stress tau. The lower boundary uses the first
cell velocity and logarithmic wall stress with roughness
origin z0 = k_s / 30. The surface is stress-free. Use nu =
1e-6 m²/s, von Kármán coefficient 0.4 and explicit interface at
k. Compare (a) no suppression by stems, using mixing length
0.4 z sqrt(1-z/h), (b) cap the interior length at the free
gap between neighboring stems, then increase again at 0.4
times distance above k, (c) repeat with the cap defined by
stem drag length 1 / (C_D m D), and (d) use the harmonic
combination of the free and clear lengths within the canopy,
then grow it linearly outside. Always enforce the surface
factor. Do not fit a cap, a velocity or an origin shift.

Use roughly 64 cells across the depth, a second mesh twice
as fine, and positive dissipation. Require velocity convergence
to better than 2% on every case for a trusted comparison. Check
all nonnegative velocities, net stress balance below 1e-7
relative, rest, symmetric sign reversal and no singular jump
under a small level change through first submergence. At
constant slope and width, increasing stem density should
not increase the mean velocity on the same bed. Evaluate
sensitivity to wall friction by subtracting 2 f u |u| / W
from available acceleration in the profile. Report differences
under k_s = 1.7 and 2.9 mm, C_D = 0.8 and 1.2, and slope
changes of ±10%. These are sensitivities, not confidence
limits. Retain and label any numerical failure.

## Decision

Report mean absolute velocity error and RMSE in m/s, signed
bias, equal-condition absolute percentage error and error
per density and height combination. For a numerical candidate
to justify transfer to other physical analogues require a
lower RMSE than every fixed marsh-roughness control and than
the single speed for the 48 and the 46, no density and height
group over 25% mean absolute error under nominal conditions,
and the mechanical and refinement checks. Also check whether
the ranking survives changing the roughness and drag, without
relabeling the best sensitivity as the nominal candidate.
Give the absolute error relative to the Huthoff scaling.
Any success serves only to motivate independent flume controls,
never changes bay roughness by itself.
