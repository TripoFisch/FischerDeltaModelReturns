# Is terminal salinity assigned to the right outfall?

Registered 29 December 2026 UTC after [the provenance audit](terminal-source-plan.md).
For each of the six 2026 development periods the modeled positive
sources at adjacent nodes 151 and 152 both averaged 0.08495054 m³/s.
The calendar changes in DeltaCD drain conductivity on the two series
had opposite signs. Mean 151 and 152 were 3,432 and 419 µS/cm in
August. November 19 gave 2,620 and 5,353. The station average in
August was 1,227 and on November 19 was 2,995. These facts motivated
the test, so none of these comparisons are blind. Verify first if
both inflows are constant to machine precision. The estimated network
distance between outlets is 1.376 km. The [old field inventory](https://www.waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/sds_srjf/sds/docs/dwr011207.pdf#page=10)
found two drainage inputs at Tom Paine. It cannot identify the
current discharge, their grid assignments or any route between them.

## Three spatial checks

For each historical input sample test three cases. Keep all other
sources, hydraulic histories and delivery commands unmodified.

1. A common supply prior. Combine only the two prescribed incoming
   EC loads and distribute their flow-weighted mean to those same
   two outlets. This is the limiting case of unresolvable positions or
   a shared drain, not a claim of hydraulic connection in the slough.
2. A label reversal. Assign each outlet the other concentration.
   Require exactly equal positive water and preserve total incoming
   EC times flow. This is a negative control and never an instruction
   to change a station label.
3. A return after one cycle of retention. Use a separate mixed pocket
   for the **difference** between the two supply series, with one day
   of water (the actual source reporting interval) as its active
   volume for each outlet. To preserve both instantaneous supply
   and nonnegativity, pass the daily sum through unchanged and
   allow the earlier difference to persist only up to the current
   sum. Reconstruct incoming 151 and 152 as half the sum plus and minus
   the available smoothed signed difference. Record clipping, memory
   and storage assumptions. This is a causal contrast of unresolved
   source timing. It is not a true drainage or salinity budget for
   each separate ditch. Initialize by the first original concentration
   pair before warm-up. Do not use any measured EC to set a weight.
   No prelaunch optimization or postlaunch override.

## Controls

Use precisely the nested-grid control trajectories and original
seven cells, time steps, observation supports, prior inputs and quality
guards. Include the same alteration during spinup. This tests spatial
allocation of available source loads. The five ordinary replays retain
all their conditional assumptions and later known inputs. No new
observation may affect a forecast. Use November 19 supplemental readings
only after the controls are fixed and keep them separate. No protected
period or holdout. Do not feed any of these arms back to the archived
network.

Require equal positive input flux where specified, pointwise sum
of assigned EC load relative error below 10⁻¹², no negative or
nonfinite input/output, whole and spinup balances within 1 ppm, exact
water, and unchanged numerical subdivision. Reject arms that do not
actually receive both mapped inputs. Record individual and regional
comparison by station, lead vetoes, held reading, prior, agency
position, hourly and scale stresses and effects at all 233 available
station windows and separately held western positions. Include paired
competitor findings only on previously matched dates and locations
if any change reaches them. No matched DSM2 claim at TPP.

Run August 19, October 3 and a November 2 challenge first. For an
arm to merit further physical work, require nominal gains on two of
these dates at either location and no serious numerical failure.
Complete all six registered starts if practical, preserving contrary
outcomes. Retain anything worse than 5% on a supported lead as a
veto. Conclude only about sensitivity until a real outfall inventory
independently resolves direction, input, transport and station
assumptions. No promotion or release from this study alone.
