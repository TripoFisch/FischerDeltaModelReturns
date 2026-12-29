# Is it missing water storage, excessive friction, or both?

December 29 2026, on the historical conditional replays only.
The [connected survey lines](tp-track-check.json) support thirteen
shallow discrepancies along DWR 185 at +2 ft NAVD88, with direct
bank support at +3 ft at only one line. This is a sensitivity
experiment, never approval to replace the entire channel geometry.
The earlier [level audit](tom-paine-hydraulics-plan.md) showed
excess drawdown in the August 19 and October 3 controls, and
different signs in November. A shallower channel could increase
friction and worsen drawdown. Lower storage may raise velocity,
alter the distribution of salt or amplify control cycling. Test
these effects against each other before considering a larger change.

## Geometry fixed independently of water and salt outcomes

Read both 2026 archived section tables without modifying them.
Confirm exact channel IDs, lengths, cross-section counts and heights
on the expanded solver. Preserve the natural physical chainage
from DWR, computational points, midpoints and all connections.
At each already supported survey line take the **largest** admissible
ratio of measured area (including ±0.10 ft) to model area at 2 ft
across both axes, two directions of projection and three linkage
radii. This gives the smallest loss of low-water area compatible
with those survey variants. Use the nearest sampling line no
farther than one model half-reach, about 76.5 m, from each virtual
section. Leave unsupported sections alone, including the upstream
terminal end.

For a ratio r, and a surface elevation z in feet, set
z' = 2 + r (z − 2) below 2 ft and leave higher elevations alone.
Insert the 2 ft break in the original linear tables. Preserve the
widths at corresponding elevations. The section area at 2 ft
decreases by the factor r. This bracket preserves the archived
width above 2 ft rather than imposing speculative banks. Its
top width below 2 ft is not a new independent measurement.
Approximate the lower wetted perimeter by compressing the vertical
part, P'² = W² + r²(P² − W²), allowing for roundoff and taking
P≥W. Above 2 ft retain the prior increment in perimeter. Check
strictly increasing elevations, positive wetted area, monotonic
stored area, geometry at high stage, widths and changes in
bank friction. Keep 1-D roughness, heat, dispersion, all gates,
withdrawals and their thresholds unchanged in the direct tests.

## Local and radical alternatives

1. Direct line. Only the section near 634 m met both the 2 and
   3 ft tests by direct survey across every projection. Perturb
   only sections within 76.5 m of that line.
2. Side trough. Use the four lines for which even the extreme
   unmeasured trough assumption retained the area discrepancy.
3. Broad limit. Use all thirteen lines, explicitly conditional on
   monotone unsurveyed outer banks and no deeper side channel.
4. Resistance control. Keep the same broad lower-area alternative
   but rescale the single channel roughness to match the original
   integrated steady friction loss at 2 ft. For prescribed unit
   discharge the loss scales with n² times the length integral
   of K⁻², K = A(A/P)^(2/3). Use composite Simpson weights over
   each point–midpoint–point triplet, n' = n sqrt(Iold/Inew).
   Require 0.01≤n'≤n. Compare the actual ratio at other stages.
   This is a process separation, never an estimate of field n.
   Effective friction elsewhere stays untouched.

## Tests and rejection

Screen the shapes at archived initial surfaces and both pilot
drawdown dates before dynamic changes. Stop infeasible or negative
storage. Use the previous direct command logging and recheck the
same 300-second operation time. Preserve initial levels and flow,
explicitly tabulate displaced storage and keep all source salt
mass in its original cells during transfer. Record concentration
changes at first use, after warm-up, after update and at the end.
If a profile is dry where the original still carried water,
distinguish that condition from solver failure. Stop any negative
or non-finite tracer. Require water and transport budgets within
one part per million, unchanged station support, no imposed stage
change, no changed tide clock and the same five-minute operation order.

Start with October 3 and repeat physically admissible alternatives
on August 19. Hold November 2 for a high-water contrast. Use
the original 2026 five 336-hour and one 332-hour development
clocks, seven-day warm-up, prior-only salinity step and
[comparison rules](demand-switch-plan.md). Include all supported
TPP, TPI, TPS level comparisons, forecast and hourly sensitivity,
the nearest prior conductivity gauge, withdrawal volumes and
full regional and matched scores where supported. No model tuning.
A candidate can continue from the two pilots if it lowers either
pressure or conductivity error without failing physical checks.
Any prediction recommendation requires both pilots to improve
mean stage and conductivity, all six starts, no material local,
spatial or lead-band harm, equal or more wins over both matched
competitors and persistence, and independent physical confirmation.
Treat all retrospective inputs, mixed station locations, partial
surveys and unresolved roughness explicitly. No operating changes,
private dates, training or releases.
