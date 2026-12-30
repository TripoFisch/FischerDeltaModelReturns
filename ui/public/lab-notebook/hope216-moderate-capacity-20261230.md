# Where do direct channel measurements stop describing the active water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-capacity-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Measured paired flows begin well above the relatively low levels where the optical shelf changes.

## Question

Can independent field sections identify the first bank contact and the later floodway flow without relying on optical labels?

## Method

Use the previously opened 2015–2023 Woodland surveys, direct field totals and simultaneous component records, with calendar years before 2020 reserved for fitting the optical transfer methods. Respect component offsets and quality classes. For paired overflows use documented component names only, require positive flow and sum within two percent of the field total. Preserve their original directions. Never pool widths of branches as if they were a single surveyed surface.

Compare the largest positive ordinary section and the smallest simultaneous overflow by flow, raw stage and specific head. Compute mean velocity Q/A, velocity head u squared divided by 2g and the width-equivalent hydraulic depth A/B. For an ideal rectangular section estimate the mean bed as stage minus area divided by width. Test whether ordinary depth, width and implied bed remain consistent across visiting equipment or offsets. Compare the raw and lifted interpretations to the conditional 3.89 m surface. Evaluate only earlier years when deriving any gate. Keep a separate fair-or-better sensitivity and a separate restriction to one hundred metres downstream of the station.

Describe the independent width and flow distributions and compare the observed onset range with a simple single-channel subcritical criterion. A critical-flow crossing requires Froude number at least one at the candidate observed section, not a sharp break in an empirical rating curve.

## Measured

Require at least four distinct positive ordinary sections and two independent branches in training, a positive separating gap at the two extrema and a stable signal across the two restrictions before accepting any onset as field located. Preserve multiple sweeps as separate times but flag shared visit identifiers. Record unsupported cases separately.

## Results

There were 69 survey times across 66 visits. Six of the 40 earlier positive survey times included simultaneous main and overflow components.

The strongest single section carried 275.52 cubic metres per second and the smallest documented pair 509.70. Their stage bounds were 6.650 and 7.095 m on the working datum, a 0.445 m interval.

Separation remained in the restricted comparisons. The largest ordinary section Froude number was 0.175. Only one later paired case was available.

## Physics

Separate flow sections support broad conveyance at high water. A slow mean current and a gap in sampled heights do not locate a critical transition or first flooding.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Use these limits as hypotheses only. Keep component flow direction and survey offsets separate.

## Limitations

Velocities are depth and width means. Local pressure, bank position, near-surface acceleration and orientation remain unobserved. A necessary check on a rectangle does not confirm that the bed has that shape.

The last single channel reading need not be the last day before actual spill. Sampling density and measurement equipment varied.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:32:11.557877+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-capacity-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-capacity-20261230.json)
