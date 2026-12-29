# Does growing rather than persistent stratification delay the flood turn?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bed-density-strain-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Shortening the distance eddies can travel improved the layer speeds, but slowing mixing under every stable profile hurt the ebb.

## Question

Does the measured bottom-to-top salt difference grow by tidal straining at the times when applying the density penalty helps?

## Method

Use the same documented instrument pairs. Measure changes in the vertical conductivity difference over one 15-minute interval and over one hour. Compare the 15-minute change against twice the preceding observed bottom-minus-mean speed times the instantaneous seaward gradient times 900 seconds. Report both magnitudes and the same-sign count for flood, ebb and slack. Do not put measured shear into a prediction.

Use instantaneous adjacent pressure for all nonregional arms. Test a measured Richardson reduction only when the stable jump grew over 15 minutes and again over one hour. Test only decaying jumps as a negative control. Also apply the change to the mixing length rather than a binary switch, limiting the neutral mixing length 0.4 H/4 by stirring speed divided by the buoyancy frequency based on half-depth spacing. Use the same controls and sensor-offset stress as before. Keep only live and past samples. Reset at missing support.

## Measured

Require both tide directions and RMS in every eligible second half to improve over neutral mixing on the same timestamps. Use the previous 80% test and preserve all failures. No selection of a fitted delay or a site-specific phase.

## Results

Near slack, the observed CM24 vertical conductivity difference changed by 560 µS/cm per 15 minutes on average in absolute terms. The measured shear times gradient estimated 93. Its sign agreed in 98 of 149 intervals. Agreement was 804 of 1,870 on flood and 664 of 1,565 on ebb.

Using 15-minute or one-hour growth to switch Richardson suppression raised RMS error from 5.732 to 6.779 or 6.795 cm/s. Applying it only during decay gave 6.354.

A buoyancy limit on stirring distance alone gave 5.466 cm/s and improved all three months. Flood timing improved from 10.08 to 6.77 minutes. Ebb worsened from 6.41 to 9.88. The adverse calibration scenario still lost at ebb.

## Physics

Local tidal straining alone cannot reconstruct the change in the observed vertical contrast. A mixing length based on buoyancy frequency is less sensitive to nearly zero shear than the earlier switch.

## Prediction

A meaningful flood gain was accompanied by an ebb penalty. These are reused development periods.

## Decision

Test the signed simulated transport tendency before applying the length limit. Retain the observations separately from the switch.

## Limitations

Vertical jumps may change because of the passage of a front or lateral inflows. Sign agreement is not a causal attribution. This follow-up is conditional on the same campaigns.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Test the signed simulated transport tendency before applying the length limit. Retain the observations separately from the switch.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bed-density-strain-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bed-density-strain-20261229.json)
