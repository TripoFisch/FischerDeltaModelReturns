# Will Sturgeon's two-dimensional water calculation hold back the Dutch high sill?

Registered 29 December 2026 UTC after the reduced pressure trials.
[Source measurements and limits](sill-evidence.md) and
[the reduced challenge](sill-pressure-plan.md) are fixed. All
target shares are known. No parameter selection from those
outcomes, no gate or Delta runs. Retain unsuccessful trials.

## Geometry and forcing

Use a single native 2.1.3 Saint-Venant flooded block. Cover
x = 0 to 12 m and y = 0 to 2.6 m, with the outlet at the
downstream acoustic profile. Take the initial horizontal bed
as zero. At x < 4 m, close the upstream side of the riprap bank
through y = 1 m. At x = 4–7.95 m, center the entrance sill
at y = 0.9 m. Keep a 1:2.5 slope on both sides. The prototype
two-metre crest scales to 1/30 m. This is an assumed crest
width in the laboratory. Use 0.10 m height for the downstream
divider and the two heights and signed ramps fixed by the
laser-area alternative in the pressure experiment. Retain
crests by assigning the local crosswise maximum at the center
of each longitudinal strip. Include half-open coordinates
for cells centered exactly on a longitudinal boundary. This
method is intentionally conservative about barriers. Compare
with ordinary cell-center sampling. Preserve open paths over
and around the divider. Assign both outlet stages to the same
nominal tail and split the flux by y = 1 m, the approximate
outlet threshold. Also report the fraction assigned using
y = 0.9 m. These differing conventions matter in high water.

Use Table 3.1's two B-case inflows as supplied flow and depths
as provisional tail conditions. Each arm receives the same
pressure and the inlet a total discharge only, ramped over
30 s. Start from still water, use no bed motion. Grain-based
friction from the pressure experiment is applied to all wet
cells. Inspect approach depth averaged over x = 2 to 4 m
and the main free width. Do not use downstream outlet fractions
as forcing. Check the implied approach against the representative
published depths to within 5%. Do not adjust stages to fit them.

## Trial sequence

1. At 100 mm spacing use the semi-implicit scheme, with network
   step 0.1 s and native adaptive control. Run still water at
   the low and high levels and a transverse mirror on B1 and B2
   as well as the normal geometry. Verify both barriers.
   Compare all eight cases if the block runs.
2. Repeat all eight with cell-center topography. This tests a
   false low-water shortcut when the divider falls between rows.
3. Repeat all eight at 100 mm on the protected ridges with design
   heights instead of measured areas. This asks whether simplified
   representation removes the observable variation.
4. Challenge A1, D1 and B2 on a halved grid and half time step.
   Include designs and center samples if either passes the
   nominal split screen. Repeat all candidates that pass these
   checks on all eight at fine spacing, at 92 mm crest height,
   and at both ±5% tail shifts. Compare explicit momentum for
   A1, D1 and B2 on the nominal protected grid. If solver or
   resource limits prevent a full matrix, retain attempted jobs
   and report unrun tests without claiming success. Stop any
   single integration exceeding 600 CPU seconds or 200 MB.

## Evaluation

Use signed outlet face integrals across the final 20 s relative
to net outflow. Report over-divider flows separately if native
face counts are available. Check still-water drift under 1e-8 m
and mirror discrepancies below 0.05 share point and 0.05 mm.
Check cumulative volume closure below one part per million of
absolute boundary exchange, positive net volume in both arms,
pressure boundaries within 1e-8 m, and actual net outflow within
0.1% of the imposed inflow. Evaluate after 240 s and extend once
to 480 s if unsettled. A steady comparison requires the peak
to peak one-second branch-share range below 0.2 point and
approach level range below 0.1 mm. Never treat an unsettled
mean as a verified split.

Use the same nominal hydraulic screen as the pressure experiment.
Report all eight share errors, span inclusion, high-flow variation
and the recovered low-flow contrast. In addition to the declared
numerical checks require absolute mean error below the directional
4.93 points, both observed high and low water crest states, agreement
within one share point under refinement, and no net reverse outlet
flow. Do not score an artificial overtopping passage as evidence in
favor of a solver. A plausible response in a mobile-bed experiment
would only motivate a later transfer, after alternative heights and
tails agree. No field promotion.
