# How much gauge error could reverse the comparison?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-uncertainty-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Head-to-head differences against an adjusted NOAA tide can be small enough for plausible measurement changes to matter.

## Question

If a tide level or velocity reading is wrong, how much would it have to change to erase the observed advantage?

## Method

Additional diagnostic registered after the transfer code freeze and before reviewing 2024 targets. Keep the prediction comparison fixed. For each station and exact target time collect all overlapping paired squared-error differences and the sum of differences between the two predictions. The quadratic observation terms cancel. A perturbation in one reading changes every launch that used it. Aggregate by actual timestamp first. Do not give the same reading conflicting signs.

Compute the smallest uniform bound on changes in the observations that can remove the sign of the total squared-error difference. Use an absolute level perturbation for stage and Euclidean speed perturbation for vectors. Compute the analogous threshold for a constant station bias and the sign after removing the single most influential target clock. Apply the same method to the hour-by-hour instrument scatter reported by NOAA for level readings. Mark absent scatter. It is the standard deviation of one-second samples, without an assumption about absolute instrument accuracy.

Use the full 14 days and first 48 hours with the original main coverage rules at every gauge for primary and secondary water and current candidates against the historical control, NOAA reference and equal-offset reference where supplied. Do not call unmatched current bins a verified external win. Keep repeated launches, finite readings and any missing cycles explicit. Conditional on the original inputs. Never replace a measured target or fit a correction to these margins.

## Measured

Show the radius in centimetres or centimetres per second and separate the physically stronger constant-bias case. Also report the impact of a hypothetical ±1 cm or 1 cm/s bound as a stress test, without making a claim about sensor accuracy. Stop short of measurement-error correction or model selection. A small margin makes the sign unresolved at that scale.

## Results

In 2024 the smallest variable perturbation bound needed to tie the original control is 3.34 cm. Against adjusted NOAA it is 0.18 cm at Port Chicago and 0.21 cm at Point Reyes.

The displayed signs survive deleting a single measurement time across every overlapping launch. These worst-case bounds permit simultaneous changes at different times, each shared across all launches that used that reading.

## Physics

An adversarial bound is a sensitivity measure. It does not assert that the gauge has the indicated error. A constant datum shift and time-varying errors have different effects.

## Prediction

The broad improvement over the original tide is more robust than the small differences with adjusted NOAA. Input errors during initialization can also change the forecast.

## Decision

Report margins and station support alongside the scores. Do not reject individual readings because a rival scores better.

## Limitations

A bad input gauge can affect a model initialization as well as the target. The check holds forecasts fixed and does not reconstruct that coupled effect. Bounding a possible perturbation is not evidence the error occurred.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Report margins and station support alongside the scores. Do not reject individual readings because a rival scores better.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-uncertainty-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-uncertainty-20261229.json)
