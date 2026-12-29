# Predetermined sounding windows

Sampling detail chosen December 29 2026 following the layer metadata,
before requesting soundings. Ledger for the [Tom Paine physical audit](tom-paine-hydraulics-plan.md).

For January 2018 and the 2021–22 single-beam layer, center 100 m
square queries on the end of water at channel 185, 20%, 50%, 80%
and the downstream end. Repeat halfway down segments 186–194,
including the intake. Use the full source centerline projected
to EPSG:26910 and aligned by the end nodes as in the previous map
study. Also query the exact TPP platform position. Where June
2018 metadata identify a wider eastern coverage with section
measurements, repeat near the five 185 locations as coverage
allows. Keep source survey and coordinate units separate. Use
only explicit point and height attributes. Do not infer vertical
units from how well they match a model.

Filter points to chainage within 40 m of the center and laterally
within ¾ of the mapped width or 20 m, whichever is larger, in
each direction. Exclude out-of-axis endpoints with unresolved
location error. For bed-support checks require at least 8 distinct
horizontal positions in a 10 m bin covering both sides of the axis
and at least half of reference width. Use the 10th percentile
height for low-bed comparisons, with the minimum as secondary.
Preserve support, transverse range, heights and service truncation.
Report axial-only points as context. Repeat with the reduced axis
to expose mapping sensitivity where possible.

Never interpolate a bank from unsupported submerged survey data.
Use a source with explicit elevation and datum to screen a proposed
lower operating threshold or explain geometry, never to import an
unverified absolute bed. No channel edits in this experiment.
