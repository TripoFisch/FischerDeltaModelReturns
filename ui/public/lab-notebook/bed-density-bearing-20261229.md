# Which direction do the current meters actually measure?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bed-density-bearing-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The three instruments use very different downstream directions. The bends are large enough to affect any projection of a salt gradient.

## Question

Are straight lines between salinity stations a good guide to the lower and upper currents?

## Method

Regress the released downstream component on east and north speed without intercept using wet bins below 85% of pressure height, absolute speeds below 6 m/s. Check stability across fortnights and depth halves. Estimate the principal axis independently from the velocity covariance and point it downstream.

Check whether angles change the sign of the gradient along the station chord. Retain weak months. Use a fixed contiguous bin set with at least 90% wet support, minimum five bins, complete profiles only.

## Measured

Report clockwise bearings, norm, reconstruction RMS, principal axis and projection. Flag rotation error above 2 cm/s or norm farther than 0.02 from one. No adjustment to the provider headings.

## Results

The east and north readings reproduce 278° downstream at CM24, 234° at CM31 and 224° at Toland. Both depth groups and both sampled fortnights agree at each available site.

Seven site-months had profiles. Every fit passed the norm and 2 cm/s limits. The independently estimated principal axes range from 272.90° to 277.70° at CM24 and stay within 1° of the other two recorded axes.

There were no usable CM31 profiles in August 2021 or Toland profiles in August 2022. The partial August 2021 Toland record contributed 1,664 complete profiles.

## Physics

The component identity establishes the chosen downstream axes. The covariance check uses the same instrument and cannot independently validate compass alignment.

## Prediction

No forecast was made.

## Decision

Use the documented rotations in research. Test the projected and unprojected pressure differences separately.

## Limitations

Chords use gauge metadata. A chord cannot establish the actual length, curvature or bed slope of a channel.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Use the documented rotations in research. Test the projected and unprojected pressure differences separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bed-density-bearing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bed-density-bearing-20261229.json)
