# Does a pressure gradient follow the waterway or the straight survey line?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bed-density-path-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A nearby instantaneous salt difference reduced both flood and ebb timing errors while still missing most opposing currents.

## Question

The triangle can reverse the implied force where both measured station differences are positive. Can a bend-aware one-dimensional path avoid this and improve both tide reversals?

## Method

Use the seaward adjacent pair at CM31 and the sole adjacent pair at CM24 and TOL. Compare the true regional CDEC 30 km reference, 25-hour straight chord, instantaneous chord and a circular path. Infer arc length from chord and the difference in provider axes at each end, using the available months of fixed instrument headings. Also test the arc with a trailing M2 quarter-period (3 h rounded) and instantaneous contrast. Do not fit the radius or choose separate site rules.

Use the same layer equation for each mechanism. Reproduce the bed-observed crossing detector at 2 cm/s with unique same-direction matches in 90 minutes. Require two samples either side, no gap, report lost or extra turns, common-turn errors in each direction, sampled opposite directions and first and second fortnight errors. Leave Toland and any record below 80% in either half visible as partial.

An independent 15-minute sensor offset test shifts one lower sensor each way for the instantaneous chord. Align all clocks and masks and retain the true 30 km comparator. A circular arc is only a length sensitivity. Compare its predicted chord direction to the actual station chord before treating it as geometry.

## Measured

Require every supported second-half RMS error and both mean common-turn errors to improve on the regional reference without fewer matched turns. Counts are per sampled layer, not independent tides. No operational promotion.

## Results

Five eligible site-months supplied 6,287 common second-half samples. The regional 30 km control had 5.353 cm/s RMS error, the local 25-hour chord 5.290 and the instantaneous chord 5.257. Both local versions improved all five records. A one-sample delay retained four wins.

The instantaneous chord reduced pooled flood timing error from 9.13 to 8.65 minutes and ebb error from 6.04 to 5.76. Every method matched all 260 flood and 262 ebb turns with no extras. Changes are small against 15-minute sampling.

Only 27 intervals had simulated opposing currents against 218 observed. The circular arc missed the actual chord heading by 20° or 24°, and its instantaneous version gave 5.264 cm/s.

## Physics

The local pressure timing is useful. End current directions do not define a unique curved channel.

## Prediction

Both pooled directions improve in a conditional reconstruction. Missing opposing currents and clock sensitivity remain substantial.

## Decision

Use instantaneous adjacent pressure as a research control. Do not adopt the fitted circular geometry or change the live model.

## Limitations

Tidal current axes need not be channel tangents. This is a reconstruction with observations on every step. The named windows were seen in previous tests.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Use instantaneous adjacent pressure as a research control. Do not adopt the fitted circular geometry or change the live model.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bed-density-path-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bed-density-path-20261229.json)
