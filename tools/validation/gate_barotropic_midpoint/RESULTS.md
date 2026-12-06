# A common energy metric survives changing clocks; accuracy still needs refinement

All 30 graph cases and the separate oscillator pass the frozen stage-1 checks.
These are manufactured fixed-coefficient equations, not a replacement for
native Layered Gate and not an observed-current or forecast evaluation.
Positive cell storage, face area and face distance are fixed throughout.

## Energy, water and momentum

Across the 22 midpoint graph cases, the maximum local water residual is
3.50e-12 m³ and the maximum cumulative global water residual is 2.59e-10 m³.
The maximum momentum residual is 1.36e-17 m/s; the maximum SPD backward solve
error is 3.74e-16. Maximum cumulative energy/work discrepancy is 1.58e-13 in
the energy metric's units, m⁵/s². Multiplication by a constant density would
convert that metric to physical energy in joules.

The independently assembled weighted-skew identity has relative error at
most 1.49e-16, and the Cayley common-energy identity at most 2.05e-15.
Reversing every face orientation produces identical surfaces and exactly
sign-reversed velocities. Constant-level/constant-flow state changes are
at most 3.20e-18 in their respective units.

The finite-column control is one graph with explicit internal storage nodes.
It closes water and energy, while its final weighted state error against the
exact semidiscrete reference is 0.168. The nonuniform closed geometry gives
0.544. Conservation alone does not establish an accurate trajectory.

## All retained-clock controls

Each row starts a fresh linear Dirichlet mode-27 state and uses an unchanged
accepted-step sequence from the prior native experiment. The early cases
cover 0–12000 seconds; the terminal segment covers only 324 seconds with its
original offset retained. The baseline is mathematical linear kick/drift,
not a new native simulation. State error is the final energy-weighted norm
relative to the exact semidiscrete solution.

| Retained clock | Kick/drift maximum E/E₀ | Midpoint maximum E/E₀ | Midpoint final relative state error |
|---|---:|---:|---:|
| coupled15 early | 1.506 | 1 + 6e-15 | 0.852 |
| coupled30 early | 2.219e16 | 1 + 2.0e-14 | 1.632 |
| coupled30 terminal | 3.333 | 1 + 2.9e-15 | 1.979 |
| coupled30 equal early | 1.491 | 1 + 2.23e-13 | 0.286 |
| coupled30 half-CFL early | 1.318 | 1 + 5.55e-14 | 1.943 |
| coupled60 early | 4.111e7 | 1 + 3.3e-15 | 1.718 |
| prescribed fine-boundary replay30 early | 1.811e16 | 1 + 4.2e-15 | 1.618 |
| prescribed fine-boundary replay30 equal early | 1.491 | 1 + 2.23e-13 | 0.286 |

The coupled30 and replay30 mathematical baselines first reach nonpositive
physical depth at 7538.772106 and 7538.772262 seconds. Their later trajectories
are retained and explicitly nonphysical. Midpoint accepts no nonpositive
depth in this matrix. It does not have a general positivity theorem: the
implementation refuses an invalid candidate without clipping or mutation.

The dimensionless hω=[1,1.9] oscillator keeps norm² within 4.22e-15 of one
under midpoint over 100 cycles, while kick/drift reaches 1.69e75. Both follow
their independently checked discrete recurrences. The reviewer's pre-outcome
oracle predicts midpoint phase 2.44682 radians per cycle versus exact 2.9;
stable amplitude still has appreciable phase error.

## Time refinement and spatial dispersion

All nine periodic controls use the same physical grid and compare at exactly
600 seconds. Their traveling-wave initialization respects staggered cell and
face positions. Values below are relative weighted state errors against the
exact **semidiscrete** oscillator.

| Resolved periodic mode | h=0.5 s | h=0.25 s | h=0.125 s | successive error ratios |
|---|---:|---:|---:|---:|
| 3 | 0.009732 | 0.002434 | 0.0006084 | 3.9990, 3.9998 |
| 11 | 0.27136 | 0.06819 | 0.01706 | 3.9797, 3.9971 |
| 15 | 0.38832 | 0.09793 | 0.02451 | 3.9651, 3.9957 |

Every frozen ratio lies within 3.5–4.5. The finest-step semidiscrete phase
errors are 0.000608, 0.017059 and 0.024511 radians. Corresponding continuum
phase errors are 0.80685, 37.6704 and 90.8174 radians. The latter include
unchanged spatial dispersion and are not eliminated by time refinement.

## Prescribed work and independent oracle

The prescribed-head/source control retains a signed external-owner water
ledger: -28.5753666 m³, meaning net supply into the internal domain. Its
explicit source contributes -1.493e-6 m³. Global water residual is below
5.99e-13 m³. The maximum cumulative energy-work discrepancy is 6.61e-15.
This verifies the discrete midpoint quadrature identity, not exact response
to the continuous sinusoidal forcing.

The root reviewer's independent oracle was written before these outcomes
and imports none of the implementation. A later explicit comparison matches
its modal radii/phases within 6.67e-16/4.45e-16 and its one-port states within
1.39e-17. The largest water-amount difference is 7.28e-12 m³. Exact oracle
source, receipt and comparison are retained.

## Limits and decision

No native/default code, physical mixing, scalar transport, observation mask
or regional forcing was changed. The shared fixed metric is the key proof
assumption; varying depth/face area would change it. Nonlinear advection,
friction, wind, stratification, entrainment, wet/dry fronts and native basin
coupling need separate derivations and tests. No passive tracer stage was
launched. This is a useful linear stability component with substantial
accuracy limits, not a validated hydraulic replacement.
