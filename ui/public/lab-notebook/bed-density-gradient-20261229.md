# Does the local salt difference support a landward current near the bed?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bed-density-gradient-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The measured seaward salt difference persists across both reaches. In January the vertical difference nearly disappears at Toland while remaining large at Bay Point.

## Question

Does the measured longitudinal contrast still point inland after projecting along the recorded channel, and is deeper water saltier?

## Method

Retrieve USGS 00095 at Bay Point 24A, Van Sickle and Toland. Separate sensors by series and documented height only. Keep approved readings, explicit UTC clocks, no interpolation. Compare adjacent pairs with the same endpoint contrast spread over 30 km. Compare to the previous regional pressure study separately.

Use a trailing 25-hour mean requiring 90% coverage. Lower sensor difference divided by chord, then projected onto the provider axis. Compare instantaneous differences, ±15 minute clock perturbation and worst-case opposing 5% conductivity shifts. Report upper or secondary instrument as a distinct check wherever documented.

Diagnostic baroclinic forcing is 9.81 times sampled thickness times 0.00075/1500 times projected conductivity gradient divided by four. Test direction of lower-minus-upper half shear near observed slack, |mean| < 0.05 m/s. Report first and second fortnight separately, no fitting.

## Measured

Report supports, gradients and signed shear in the same data. Require stable salt sign under shifts and independent depth support before interpreting stratification. No promotion.

## Results

The 18 public USGS queries returned 49,960 readings. Every eligible 25-hour lower-sensor contrast was positive under opposing 5% errors and one 15-minute shift. Both station pairs retained that sign in all three months.

January lower minus upper averaged 1,734 µS/cm at Bay Point and 18 at Toland using trailing means. Only 97 of 1,431 Toland comparisons retained a reliably positive sign under the stress scenario, versus 2,686 of 2,686 at Bay Point.

Toland averaged −347 µS/cm in August 2021. Preserve this unexpected sign for review. CM31 has a separate series without a height label. It cannot document vertical layering.

## Physics

Winter Toland water may be too weakly stratified for a persistent bottom return. Uncertain heights, missing observations and lateral separation prevent a firm physical attribution.

## Prediction

The gradients are measured retrospectively, with no forecast claim.

## Decision

Keep the local lower-sensor gradient for testing. Do not infer a CM31 upper sensor or a verified reversed density gradient at Toland.

## Limitations

Specific conductance is a density proxy. The barotropic head, temperature and lateral pressure are unmeasured. Sensitivities are scenarios, not instrument tolerances.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the local lower-sensor gradient for testing. Do not infer a CM31 upper sensor or a verified reversed density gradient at Toland.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bed-density-gradient-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bed-density-gradient-20261229.json)
