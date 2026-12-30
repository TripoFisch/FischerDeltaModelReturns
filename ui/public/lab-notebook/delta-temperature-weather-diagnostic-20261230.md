# How much of the cold Delta replay came from its weather?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-weather-diagnostic-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The assumed wind stayed near 7.6 m/s throughout a period that averaged 2.2 m/s. Supplying measured weather cut the original model's temperature error from 2.17 to 0.94 °C. This is a hindsight diagnostic.

## Question

Would the channels still get too cold if the model knew how the weather turned out?

## Method

Keep the November replay's water and inflow temperatures unchanged. Substitute measured weather only after issue on the two predeclared heat laws.

Cross the original heat budget and an alternative based on measured lake exchange coefficients with two meteorological inputs. Use either the original flat extension or atmospheric conditions measured after issue. The lake case sets the dimensionless coefficients for sensible and latent heat transfer at 0.0014 and 0.0010. Both cases share the same incoming water temperatures, including drainage, and identical water movement.

Combine measured air temperature, dew point, wind, cloud and pressure from the existing regional stations through December 3 at 08:00 UTC. Require the pre-issue state to match exactly within each comparison. Reject failed budgets, unlike timestamps, missing channels or changed readings.

## Measured

Compare temperature predictions at the same 6,571 CDEC readings in the November audit. Measure pooled root mean square error (RMSE), average signed error, early and later responses, and differences across sites. Check stability across three-day blocks of paired lead times.

At every one of 1,328 post-issue quarters, the station blend had either a measurement or valid interpolation. Air temperature, dew point, wind and pressure had at least one exact value at 1,325 quarters. Cloud had one at 417. Other quarters used the original interpolation limit of six hours.

## Results

The flat extension kept wind speed at 7.59 m/s and cloud cover at 97%. The measured blend averaged 2.18 m/s and 54% cloud. Measured air temperature averaged 10.58 °C against the assumed 9.99 °C. Several atmospheric variables changed together.

With the original heat transfer law, measured weather reduced pooled RMSE from 2.174 to 0.940 °C. Every station improved. Average bias fell from 1.980 to 0.792 °C too cold. In the middle 95% of paired block resamples, the RMSE reduction ranged from 0.78 to 1.63 °C.

With the lake exchange coefficients, measured weather reduced pooled RMSE from 1.535 to 0.392 °C. The block sensitivity range was 0.51 to 1.61 °C lower. Bias was 0.009 °C too cold. Five stations improved, but Rio Vista worsened from 0.309 to 0.601 °C.

Weather and the heat transfer law both mattered. Switching to the lake coefficients cut error by 0.639 °C with held weather and 0.547 °C with later observed weather. The latter combination had an RMSE of 0.389 °C over days one to seven and 0.397 °C over the remaining hours. Its absolute error exceeded 0.675 °C at roughly one in ten matched readings.

## Physics

The fixed atmospheric extension explains a substantial portion of the cooling in this replay. The alternative transfer law improves pooled errors with either weather source. Both effects need confirmation outside this weather episode.

## Prediction

These numbers cannot be claimed as forecast skill. They include actual weather through the end of the comparison.

## Decision

Prioritize verifiable forecast weather and test issue-limited fallback behavior separately. Do not adopt the hindsight input, promote a heat law from this comparison or alter the scorecard.

## Limitations

The observed-weather intervention intentionally reads later atmospheric measurements. Those readings were not available at issue. It estimates sensitivity to the missing weather trajectory, never issued forecast accuracy. The prospective December 27 study stayed sealed.

This is one cool-season window. The experiment changed all weather variables together and cannot attribute the benefit to wind alone. Interpolation and spatial averaging do not recover conditions at every channel.

Lake coefficients are a mechanism test. Riverbank shelter, air stability, radiation, gauge position and model representation may still matter. The near-zero pooled bias includes errors of opposite sign. Temporal resampling is a sensitivity test only.

## Reproduction

Use the offline checks or the linked instructions for four separate solver processes. Reproduce the same channel order, weather interpolation and held temperatures at the drains. Inspect the weather coverage and net energy receipts. Exact numerical replay requires the archived hydrodynamic and measurement inputs on the private guest.

## Record history

- 2026-12-30 · Registered the weather intervention after the first temperature comparison and before examining diagnostic inputs or results.
- 2026-12-30 · Matched all four budget-checked cases at the same target times. Recorded the site regression and the distinction between weather sensitivity and actual forecast performance.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-weather-diagnostic-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-temperature-weather-diagnostic-20261230.json)
