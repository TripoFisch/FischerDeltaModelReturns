# How much Sacramento water actually travels through the marsh?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-followup-residence-20261229.html) · Sherman Lake marsh transport and passage · 2026-12-29 · completed

The apparent marsh margins barely changed net passage. The large open pool changed timing enough to warrant a separate width test.

## Question

Do storage, lateral exchange and the order of bank drainage change Sherman Lake passage on all six historical forcing periods?

## Method

Use the same ten reaches and five entry faces, including opposite flow on the western route. Carry a conservative last-entry label for each exterior port and the initial water, using sign-consistent, substepped finite volumes, complete junction mixing, no salt source and no additional groundwater. Retain the original reach volumes, external flow and all junctions. Carry first moments of time since last entry, and keep initial-water ages separate.

Compare no storage to a fixed fractional side volume in the two independently flagged reaches, a dynamic floodable fringe taking the excess above case minimum, and the dynamic storage replacing complete lateral mixing with ordered last-in first-out drainage. Use the inverse angular M2 frequency as an illustrative explicit exchange time for the mixed cases and bracket with a quarter and four times that memory. Include the limit of no exchange. An independent control applies the same storage law to the broader, well-mapped pool 297. No altered water can leave the inventory twice.

Keep the full 5 by 6 input-output matrix, retained source mass and ages. Repeat at one box per reach and two nested spatial discretizations based on mapped hydraulic lengths. Compare both directions of Sacramento and Donlon exchange, same-side returns and their travel times, Broad Slough and interior trapping. Cross-check the single-box baseline against earlier independently computed trajectories. Reject any failed water or label closure rather than hiding the row.

## Measured

All dates and directions must be present. Require nonnegative label mass and partition error below 10⁻⁶, closure by source better than 10⁻⁶ relative and agreement with the earlier single-box routing within 10⁻⁵ m³/s. Retain a numerical sensitivity as robust only if its paired sign agrees on five of six dates at both distributed resolutions, its median effect exceeds the change of that effect after refinement, and explicitly show whether the effect exceeds the raw baseline resolution change. Treat every other outcome as unresolved.

## Results

All 198 routings closed by source within 1.1 × 10⁻¹⁴ relative. The one-box control matched prior individual exit rates to within 4 × 10⁻¹⁴ m³/s. On the finest grid, Sacramento-to-Donlon transport spanned 8.72–11.35 m³/s and reverse transport 1.16–4.96 m³/s.

The two flagged fringes changed median net passage by +0.00024 m³/s, with three gains and three losses against a 0.02973 m³/s baseline grid change. Ordered instead of mixed passive drainage shifted net passage by +0.00019 m³/s. Neither cleared the resolution check.

Treating all water above the case minimum in 297 as side storage delayed the Sacramento-to-Donlon passage by a median 0.79 hours and reduced net tagged transport by 0.046 m³/s. The direction held on both distributed grids for all six dates. The single-box signs reversed.

## Physics

The detector follows last entry through exit. Source inventory and age are conserved to roundoff within the fixed hydraulic trajectories. Storage in the large lake matters under the deliberately extreme assumption.

## Prediction

There is no paired observation of passage or age here. These are retrospective route sensitivities.

## Decision

Do not promote a fringe change. Replace the extreme 297 assumption with measured width alternatives and refine again.

## Limitations

A last-entry tracer does not track repeated exits and returns. The case-end age distribution is censored. No passage observation, outside forecast or fish survival data enter the test.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records hashes for the public donor files and six private water archives. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Do not promote a fringe change. Replace the extreme 297 assumption with measured width alternatives and refine again.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-followup-residence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-followup-residence-20261229.json)
