# Do measured contractions improve local current direction or timing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/branch-dynamics-20261231.html) · Forecast scoring · 2026-12-31 · completed

Redistributing channel area changed flow error by less than 0.02 m³/s at either slough. More detail along the two branches alone did not resolve the shared miss. None of the three alternatives cleared both timing and wider network checks.

## Question

After reading flow at the actual monitoring position, does a volume-conserving representation of longitudinal shape help both Sutter and Steamboat without making other gauges worse?

## Method

Require all 24 existing measurements of model output to match the earlier positions and signed volume controls before changing a section. Keep the original tidal boundaries and historical operations. Compare the mapped wetland case to denser grid points alone, surveyed changes in channel shape and one equivalent resistance.

Use the previously checked FOURPT volume weights. Preserve junctions and endpoints. Correct only the internal initial surface for equal water volume. Read the nearest pair of internal hydraulic points as well as the old chord for each station. Include each agency position, the aerial alternatives and the previous midpoint.

Preserve the same six development starts. Evaluate 15-minute flows, centered water levels, sign and timing. Repeat without any timestamps that fell on a subdivided step and with each supported start left out. Check losses at all ten gauges.

## Measured

Flow RMS error in m³/s, absolute twice-daily timing discrepancy in minutes, centered stage RMS error, strong current direction errors and water conservation on both branches.

## Results

All 42 hydraulic cases finished. The largest branch volume discrepancy summed over a launch was under 0.00013% of gross throughput. Eleven of 8,048 quarter hours intersected a sampled subdivision in at least one case.

At Reclamation positions with native internal interpolation, later Sutter flow error was 47.93 m³/s for Sturgeon and 47.89 for matched DSM2 across 5,266 samples. The linked development case gave 28.988. Grid refinement, distributed shape and equivalent resistance gave 29.007, 29.001 and 29.080.

Across 2,667 supported later Steamboat samples, Sturgeon scored 41.77 m³/s and matched DSM2 41.82. The linked case gave 44.286. Refinement, distributed shape and equivalent resistance gave 44.256, 44.302 and 44.213. Equivalent resistance raised the timing miss from 45.80 to 45.93 minutes.

Against the linked control, later discharge error rose at five gauges with refinement and six gauges with each other approach. The alternatives added at least one strong direction error. Earlier Steamboat discharge error also remained above 24 m³/s compared with 19.32 in original Sturgeon.

Across the tested locations and subdivision masks, the original later Sutter error spanned 47.77 to 48.02 m³/s. The distributed shape change versus the linked case at the current coordinate was much smaller than that span.

## Physics

Refinement changes how a gauge away from the center reads a current as well as changing the numerical flow. At Steamboat, the original Sturgeon error fell from 41.84 to 41.77 m³/s simply by reading the existing internal solution at that location. This difference cannot establish a benefit of new channel geometry.

## Prediction

Conserving water was necessary for the test. It did not guarantee the right current, its timing or a better estimate elsewhere. The two principal gauges do not share the same sample count.

## Decision

Reject all three hydraulic changes. Preserve the gauge projection as a separate sensitivity. Follow the error shared by both sloughs through the larger river and the gate history.

## Limitations

One-dimensional section flows do not locate a current across the width of a bend. The range across mapped positions is a sensitivity, not a calibrated meter error bar. Downstream water contact dates remain uncertain.

The cases used historical operations and boundary conditions. The permitted starts have been studied before. This is development evidence, not an advance forecast score.

## Reproduction

Reproduce the 24 exact controls first, then the 18 paired geometry trials with shape_histories.py. Use grade_shape.py and verify_shape.py as described in reproduction.md.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject all three hydraulic changes. Preserve the gauge projection as a separate sensitivity. Follow the error shared by both sloughs through the larger river and the gate history.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/branch-dynamics-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/branch-dynamics-20261231.json)
