# Which part of the water column reverses first?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bed-observed-slack-20261229.html) · Observed tidal shear and flow reversals · 2026-12-29 · completed

At Roe Island Channel, the lower current turned inland 34 minutes earlier but turned seaward 17 minutes later. A single harmonic offset misses this asymmetry.

## Question

Do near-bed and upper currents measurably oppose one another around tidal slack in Suisun Bay, Carquinez Strait and the Hudson?

## Method

Project NOAA metric speed and direction onto the published local flood heading. Positive means flood. Use paired averages of the deepest two valid nominal bins and the upper two below the most surface-exposed bin. Require both members. Compare with two equal-thickness layers and the bin-weighted mean over the common interior profile. Do not infer cross-channel discharge.

Locate sustained sign changes in the mean and the two depth series. Match a unique crossing in each depth within 90 minutes of each mean event, by direction, using contiguous timestamps. Interpolate within the bracketing samples. Require the new and old directions to be sustained. Report the time of upper reversal minus the time of lower reversal, positive for a bottom lead. Report event counts, missing pairs, robust spread, both directions, profiles with opposing signs near slack and their rates overall. Fit the M2 phase difference separately from individual events.

Challenge results with heading offsets of ±10°, a wider speed floor, adjacent depth choices, the half-depth means and both offsets of every-other-sample timing. Propagate the bracketing sample intervals into a conservative sign check. Treat a common timestamp shift as canceling only within the same instrument.

## Measured

Require at least 12 paired events per direction and usable coverage. Call a direction consistent only with at least two thirds of that direction agreeing, a median exceeding one original sample interval in magnitude and the same median sign at both headings, both timing offsets and the half-profile check. Report weaker evidence and sign changes without removing them. Evaluate the first and second fortnight separately.

## Results

Lower water led on all 52 matched flood turns at Roe. Upper water led on 53 of 54 ebb turns. The median lower lead was +33.64 minutes for flood and −16.96 for ebb. Fifty-one flood and 44 ebb separations exceeded twice the six-minute sample interval in the dominant direction.

Opposition at 2 cm/s or more in each band occurred on 7.61% of valid Roe samples. Averaging the sampled column into equal halves reduced the median leads to +22.85 and −13.54 minutes. The fitted M2 harmonic alone showed a +15.17 minute lead.

At Carquinez Strait and Middle Point the lower current led the flood by 26.31 and 33.08 minutes, with no consistent ebb ordering. The Hudson entrance showed +104.02 and +12.66 minutes among 46 of 54 flood and 45 of 54 ebb turns matched to the column mean.

## Physics

The timing depends on tidal direction, station and vertical support. The direction checks include heading changes, neighboring bins and coarser sampling. A common shift of one instrument clock does not affect the within-profile lag.

## Prediction

No forecast or independent flow simulation entered this test. These are historical velocities within the measured column.

## Decision

Retain separate ebb and flood tests. Reject a universal bottom timing shift as a description of all turns.

## Limitations

Gaps, transducer orientation, side-lobe interference and lateral structure can mimic a timing difference. The observed depth mean covers sampled layers. The 1988 west Carquinez harmonic lead is a historical comparison, not a fixed field target.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain separate ebb and flood tests. Reject a universal bottom timing shift as a description of all turns.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bed-observed-slack-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bed-observed-slack-20261229.json)
