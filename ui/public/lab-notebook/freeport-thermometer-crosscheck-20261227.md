# Why is the Freeport water-temperature error so large?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-thermometer-crosscheck-20261227.html) · Biological sidecar and ecological modifiers · 2026-12-27 · completed

All 65 of the 20,539 matched Freeport readings more than 3 °C apart came from one episode on July 14 and 15.

## Question

Do simultaneous water temperatures from CDEC and USGS disagree at Freeport, or does the large error appear in both feeds?

## Method

Read USGS water temperature at 11447650 on the frozen clock. Verify source, unit and raw qualifiers. Exclude explicit estimates. Count exact matches, paired differences and missing records by month. Check for a Celsius to Fahrenheit interpretation only if the recorded units disagree. Inspect absolute differences above the existing three-degree CDEC spike threshold and same-series steps larger than that within an hour. Report long runs and status at every earlier issue including the largest error. Do not remove or replace observations.

## Measured

Report at least 24 common readings to make a monthly comparison. Require independent evidence to attribute a sensor problem. Keep observer time and actual availability separate.

## Results

All 65 of the 20,539 matched Freeport readings more than 3 °C apart came from one episode on July 14 and 15.

CDEC remained at 6.39 °C while USGS averaged 21.46 °C. Both use Celsius. By 13:15 UTC on July 15 CDEC had returned to 21.5 °C.

## Physics

One unusually cold value persisted through an entire forecast start. The pair cannot establish the cause.

## Prediction

A single episode dominates the July error.

## Decision

Preserve both feeds. Test a paired warning before changing any inputs.

## Limitations

This is a historical measurement-time comparison. Original receipt times cannot be confirmed. The feeds may not be independent. No outside forecast was available on the same issues.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Preserve both feeds. Test a paired warning before changing any inputs.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-thermometer-crosscheck-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-thermometer-crosscheck-20261227.json)
