# Are the two model connections at Discovery Bay open channels?

Registered 29 December 2026 UTC before new DEM measurements and
any forecast tests of changed hydraulic openings. Follow the
[node audit](node-197-plan.md) and the [earlier constraint law](node-valve-plan.md).
Agency references distinguish two channels at Indian Slough from internal
pumps and siphons. The 2022 USDA color imagery shows a broad eastern
entrance and a narrower western channel. The July 2024 Sentinel scene
also shows the bend and lagoon complex. No check gate is evident across
the apparent eastern opening. This cannot by itself rule out an operating
restriction, a submerged sill or unequal directional resistance.

## Geometric evidence and fixed traces

Use the two original CDFW NAIP 2022 aircraft image URLs in
[node-197-sources.json](node-197-sources.json), top left pixel origin.
Their east and west windows are 1200 by 960 physical metres at
0.8 m exported pixel spacing. Walk these center traces in pixel pairs,
picked from the images alone, from Indian Slough toward the housing.

- East. (872,451) (961,526) (1023,650) (1020,762) (1021,857)
  (1010,957) (1029,1045) (1022,1160)
- West. (955,110) (873,128) (810,156) (810,211) (854,269)
  (801,340) (747,407) (704,491) (672,601) (654,670)
- Secondary opening through the eastern island, for support only.
  (389,664) (406,719) (405,772) (410,811) (413,852)

Use the previously verified 10 m Delta DEM and exact source axes
in projected metres. Track continuous wet support on the centerline,
and width, area and minimum depth at each transect independently at
+0.5, +1 and +1.5 m NAVD88. Walk normal to the local ±20 m secant
every 10 m on the interior 15–85% of each trace, stopping at the first
cell above water or with no data. Reject truncated spans at ±250 m.
Repeat after translations of ±10 m of the source trace. Report the
10th percentile and median cross-section area for each. Require
continuous water or a resolved alternate path, at least 70% valid
cross sections and stable wet support under 10 m translations on
the two primary entrances before using relative width estimates.
No replacement of primary or secondary traces after seeing bed heights.
A narrow parallel gap of uncertain support cannot be assigned flow.
Use CDFW's documented incident plans only to confirm that two entries
exist. Do not infer dimensions from response equipment. Distinguish
topography from model coefficients and use the same original curve
for total storage.

## Physical alternatives

Use the [existing conditional development dates](gate-replay-plan.md),
unchanged channel and pool inventory, archived pre-issue salt rules and
operations, no external calibration. No holdout data, deployment
changes or new forcings. Run three independent candidate definitions.

- Admit ebb through the eastern modeled entrance using the existing
  coefficient unchanged in both directions. Keep the western opening.
- Preserve the sum of the two flood conductances but redistribute
  them in proportion to the supported entrance areas. Use their
  10th percentiles at +1 m first. Check the median and alternate
  surfaces as sensitivity bands. Keep both directions open.
- As an alternate structural control, preserve summed flood and ebb
  conductance separately. Divide each equally across the two entrances
  or by the same estimated area share when supported. This preserves
  the original directional asymmetry in aggregate while avoiding a
  modeled closure of a navigable waterway.

Repeat the unchanged 2.1.3, original one-way and minimum law on
the same geometry. Changes to modeled flow direction need evidence
of actual local timing and discharge before any field recommendation.
Where credible, preregister a distinct inertial entrance or two-body
model after these direct controls. Keep zero numerical edits outside
the isolated solver controls. Verify no other connection, storage
table or external boundary changes. Report every alternate's paired
to unchanged stage, salt and flow, step retries and signs at both
openings. Reject nonfinite, negative salt or >1 ppm conservation errors.

Pilot on October 3, August 19 and November 2. Carry physically supported
nonfailed configurations to the other dates on the original 233
station-start bank. Preserve the prior seven interval 5% veto and
holding counts, matched DSM2 comparisons at 21 supported cases and
unchanged observations. Check tidal bias and change of direction in
the nearest measured waterways and report all gauges used by name.
Look for ≥1% improvement in downstream and nearby conductivity with
no regional regression and no lower head-to-head or hold counts.
No declaration of better skill from a changed measurement algorithm.
Require robustness to the equivalent 477 control and the original
pilot schedules before recommendation. Treat every retrospective
comparison as a diagnostic, never a live forecast or new release.
