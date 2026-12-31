# How much does the choice of overflow law matter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-control-section-20261231.html) · Forecast scoring · 2026-12-31 · completed

Sturgeon’s shallow-water control section would pass more water under the saved heads. The numerical conditions for a coupled recommendation were not met.

## Question

Would Sturgeon’s shallow-water crest formula exchange a different volume on the same river and basin levels?

## Method

Compare the current pool-gate approximation, the shallow-water critical section and unsubmerged upper bound on identical five-minute head pairs. Check zero flow, sign and continuity at submergence.

Keep the exact gate-study acceptance rules. Report each available week and event, retaining failures.

## Measured

Positive and negative endpoint volumes in m³ and total absolute volume while submerged under the same simulated heads.

## Results

Seventeen of 18 crest runs produced complete head records, or 51 week and event summaries. No tolerance passed every hydraulic check.

At the middle tolerance, the four later windows gave absolute transport indices of 7.25 million m³ with the current approximation, 8.85 million m³ with the critical section and 9.35 million m³ without submergence. The change between the first two occurs only while both sides are wet above the crest.

## Physics

Applying a different law to frozen heads can show when the two formulas differ. It cannot predict their coupled effect because head and available volume change with discharge.

## Prediction

No score. The head-pair comparison is a constitutive sensitivity only. All three automated follow-up flags remain unset.

## Decision

Withhold a recommendation. Keep the complete sensitivity and the failed attempts visible while seeking an independently valid solution of the wet-to-dry transition.

## Limitations

The endpoint sums are rectangular diagnostic integrals, not integrated flux from the operated time step. Missing or numerically inadmissible trajectories preclude the registered follow-up decision.

## Reproduction

Use the paired_heads.py archive described in the prospect-gate-check entry. Run section.py PRECISION NEW_OUTPUT, test_section.py and verify_section.py.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Withhold a recommendation. Keep the complete sensitivity and the failed attempts visible while seeking an independently valid solution of the wet-to-dry transition.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-control-section-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-control-section-20261231.json)
