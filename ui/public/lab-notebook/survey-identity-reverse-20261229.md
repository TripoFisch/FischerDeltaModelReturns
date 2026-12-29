# Can a known tide and signed discharge explain Freeport's geometry better than one power law?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-reverse-20261229.html) · Field survey identity · 2026-12-29 · completed

A signed tidal section stays finite at slack but loses its forward-flow advantage at Freeport in 2024.

## Question

Freeport contains nearly all of the archived reverse flow visits. Channel area does not disappear as the tide reverses. Do current hydraulic fit assumptions break there?

## Method

With earlier Freeport single-channel measurements fit an asinh signed discharge response scaled by the median nonzero absolute training discharge. Compare signed and unsigned response, a constant log-section reference and a joint model with 12.4206 and 12 hour constituents plus 23.9345 and 25.8193 hour components, sin and cos on UTC seconds. Ridge the periodic terms toward zero with penalty four and equal weight per visit. Retain a signed, calendar-season and combined alternative. Test forward and reverse measurements separately on both 2023 and 2024. Evaluate a production power law only on its supported positive discharges. Also report the absolute-flow extension strictly as an unsupported extrapolation. Include continuous zero-crossing checks, distinct visit counts and phase limitations.

## Measured

Require finite nonzero area through slack flow and plausible cross-section variation, lower error versus production on positive flows in both years, improved paired visit-level held area, depth and width against a constant reference on reverse flows and sufficient repeated independent reverse visits. No attribution to tidal phase without a separate reference record.

## Results

The 231 earlier Freeport measurements span 37 visits including three reverse visits. The tidal estimates at zero flow remained positive through the 31-day synthetic check. The peak log discontinuity at small opposite flows was below 3e−9.

On 42 and 52 later forward observations the visit-balanced area log error changed from 0.0622 to 0.0513 and 0.0688 to 0.1139. Adding season gave 0.0404 and 0.1138. Both later years lack reverse observations.

## Physics

The nonzero section is physically plausible. Fixed UTC harmonics cannot be assumed to identify stage at a given discharge.

## Prediction

The harmonic closures deteriorate in 2024 and the primary reverse-flow comparison has no later support.

## Decision

Retain the slack continuity check. Seek measured stage and new reversals before testing a replacement law.

## Limitations

Sturgeon 2.1.3 research using the existing 2017–24 field-channel archive only. All of these dates were already used in prior channel-shape experiments. They are development and diagnostic evidence, even with a chronological fit. No new requests, 2025 rows, protected evaluations, production edits or forecast claims. The field visit time is separate from archive revision or publication time. Later location or channel metadata may describe an outcome but must not enter a predictive estimate.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses. Follow the offline instructions, then run python -B verify_identity.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-reverse-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-identity-reverse-20261229.json)
