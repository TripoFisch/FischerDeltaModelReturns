# Flushing, return flow and a real ownership defect

## What was tested

The live default publication was frozen during a user-reported Richmond and
Chipps Island dye-retention investigation. There are 99 recorded runs across
seven stages, including repeated controls and one intentionally stopped failed
pilot. They are not 99 independent validation events. All use 4,096 conservative
parcels and the coupled native Region engine. Four release phases, advection-only
controls, two Richmond location choices, raw-current substitutions and three
random seeds separate some possible causes. These are historical conditional
trajectories, not skill scores against real dye observations.

The user's relevant case is one point release in the main channel off Richmond
on November 21. The earlier eddy release is excluded from that interpretation.
Screenshots showed first visible Gate escape near day 3, subsequent re-entry,
and an upstream tail near Martinez. Reported inside-Gate masses for the 100 kg
release oscillated around 50–54 kg at several ebb snapshots and 70–78 kg at flood
snapshots. Later flood values were 75.8 and 70.6 kg on December 2 and 74.1 kg on
December 3. These are user-reported model outputs, not environmental observations,
and were not used to tune coefficients. Missing times/readings remain missing.

## What actually improved

An internal ownership-cut reflection could overshoot into the other model's
channel segment without a handoff. Subsequent routing could then reach an
unsupported junction. Repeated reflection within the owned interval, plus correct
handling of outward advection exactly on a cut, repairs this bookkeeping defect.
The new regression demonstrably fails on the old source. All 87 Rust crate tests
pass on the correction. Across 16 matched 14-day field runs, total lost parcel
units fall from 17 to zero; every corrected run has zero lost or unsupported
handoffs. The worst original case lost 7/4,096 parcels (0.17%). This is a real
conservation improvement, too small to explain the reported large retention.
It does not validate the existing rule that random-only diffusion reflects at
model joins, nor the chosen dispersion coefficient.

All 32,718 saved hourly records close their explicit mass ledger exactly,
including losses as losses rather than export. Three instrumented controls
reproduce the old trajectories exactly. An independent review makes 176,361
parity and mass/crossing checks. All 24 final seed/phase cases reach their
declared endpoints; none was silently shortened to improve a result.

## What the trajectories say

The deep-water Richmond control was chosen as the nearest triangle within 2 km
whose vertices all exceed 15 m depth, before its escape results were examined.
It is not an exact reconstruction of the user's click. At seven days, means
over three seeds are:

| Release UTC on Nov 21 | Published: ever outside Gate | Published: outside now | Raw-u/v: ever outside | Raw-u/v: outside now |
|---|---:|---:|---:|---:|
| 00:00 | 45.50% | 5.62% | 4.05% | 0.33% |
| 06:00 | 66.90% | 44.82% | 30.16% | 18.44% |
| 12:00 | 71.40% | 12.69% | 8.18% | 0.79% |
| 18:00 | 99.89% | 42.09% | 99.45% | 25.90% |

The differences between release phases are much larger than three-seed sampling
variation. Return flow is substantial: 'ever escaped' and 'outside now' describe
different things. Faster escape under published currents does not prove those
currents are more accurate. Neither counterfactual is calibrated against dye.
Published fields send 0.50–16.29% of the deep-water release into the broad
Suisun/Carquinez region by seven days, depending on phase; this is not a precise
Martinez station arrival measurement.

Chipps retention is independently reproduced. In the initial 14-day control,
3,584 parcels remain in Bay water, 509 in Delta channels and 3 are diverted.
Only 3 parcels are outside the physical Golden Gate at the final hour. Zero
parcels have entered the separate coastal mesh, whose join is well offshore.
Those are distinct boundaries: zero coastal entry does not mean zero Gate exit.
The Delta-side corrected control also retains all tracer inland or in Bay/canals,
apart from recorded diversions/exports; it has no Gate escape in this window.

## What remains unresolved

The independent water-budget audit finds net default Delta-to-Bay transport
outward (+225.35 m³/s over 14 days), not a system-wide reversed discharge.
That does not establish correct local currents, plume residence or re-entry.
The offshore seam check finds three Bay handoff-edge midpoints outside the
coastal mesh. The native receiver accepts them only after moving them by
575–2,080 m (nine midpoint/offset probes span 575–2,108 m). A nearby diagonal
coastal edge is classified as shore. The configuration already documented these
three unshared edges where the coarser WCOFS coast is land; this work quantifies
their transport consequence, not a newly established real-world shoreline.
It is a strong lead for the sharp plume edge, not exact screenshot georegistration.
Reconcile source-supported nearshore coverage rather than invent currents on
source land or enlarge the snap radius. At the checked December 4 time, shared
boundary current jumps reach 0.229 m/s despite only 1.07 m³/s difference in total
interface discharge. Wet connectivity alone is not velocity continuity.
Radar agreement at a few matched windows is insufficient
to certify this plume, especially where the source already assimilates radar.

The existing viewer's Gate metrics are attached to the Bay mesh. A transfer to
Delta can close a Bay visit even though the parcel remains geographically inside
the Gate. This experiment uses a global tagged classification that keeps Delta
and canals inside and coast outside; that diagnostic has not replaced all viewer
metrics. The wording repair clarifies initial releases and medians, but does not
claim to solve this remaining cross-model accounting limitation.

The UI's 'first leaves' was a median first-exit time, 'has come in' included an
initial release inside, and its return coefficient described time spent inside
after the first exit. Clearer wording is included. No unchanged screenshot should
be interpreted using stronger semantics. The published figure distinguishes
unique first escape from current outside mass; neither is permanent removal.

## Decision

Keep the tested conservation repair and clearer labels. Keep all slow-flushing
and adverse controls. Do not increase seaward drift or diffusion simply to make
the dye leave. Next priorities are an observed Gate/nearshore velocity and
transport contest, explicit Bay/coast seam conservation, global visit accounting,
and physical dispersion/retention validation. No forecast superiority or 14-day
probabilistic skill has been demonstrated by this experiment.
