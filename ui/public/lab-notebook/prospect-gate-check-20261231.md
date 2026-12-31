# Why did the high-water exchange fail its numerical check?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-gate-check-20261231.html) · Forecast scoring · 2026-12-31 · completed

Correcting a sign in the audit explained the apparent mismatch at the opening. The overflow still fails the numerical checks at very shallow crest depths.

## Question

Can the native weir conserve water and obey its flow law under the documented sign convention?

## Method

Reproduce all six original overflow and all six mapped no-crest trajectories. Sum the opening flux into the basin and the device flux out. Retain the original head, direction and conservation limits.

Run all four registered physical options at the original tolerance, and two tighter numerical controls both with and without the proposed crest. Check every step of the full operated trajectory before looking at forecast skill.

## Measured

Convergence, opening and device sign, head-equivalent and direct rate residuals, absolute volume imbalance, positive volume and paired reproduction of earlier calculations.

## Results

The six old and six mapped controls reproduced exactly. Across 54 attempts, two September 3 runs at the tightest tolerance stopped at step 110 after 40 iterations at node 204. That failure occurred with and without overflow.

The nominal 7 ft crest at node 307 failed all four later windows at the original 0.0001 m tolerance. Moving downstream, lowering the lip or raising it also failed at least one window.

At 0.000001 m tolerance, November 19 retained one wrong-direction step. The flow difference integrated over the scored period was 0.253 m³ in absolute value against about 6.01 million m³ of two-way exchange. The largest instantaneous rate disagreement was 0.00082 m³/s. The head above the crest at peak head-equivalent error was 0.0885 mm.

## Physics

Flow divided by vanishing opening area is numerically delicate. The opening and device directions agree once accounted for correctly, but the shallowest exchange can still reverse against the head.

## Prediction

No option supported six complete, numerically acceptable windows with its matched control. Station scoring was withheld for every option.

## Decision

Reject these overlays. Preserve the failed numerical cases. Test a nonnegative discharge law with consistent local derivatives in an independent experiment before any coupled retest.

## Limitations

The prescribed shape and elevations are design cases. This audit does not establish actual commissioning, final geometry or the size of any change in prediction error. No reserved periods were opened.

## Reproduction

Use the six clocks and registered archives from prospect-reference. Retain prior overflow and spur projections under their private directories. Run prospect_control_section_20261231/paired_heads.py SOURCE REFERENCE PRECISION date:mode for each mode in precision.py.

Run grade_precision.py PRIVATE LAB SPUR_SCORE PRECISION NEW_OUTPUT. Recheck the summaries with verify_precision.py.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject these overlays. Preserve the failed numerical cases. Test a nonnegative discharge law with consistent local derivatives in an independent experiment before any coupled retest.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-gate-check-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-gate-check-20261231.json)
