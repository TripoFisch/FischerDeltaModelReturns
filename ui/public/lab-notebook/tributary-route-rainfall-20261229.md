# Which part of the storm error comes from the weather forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-rainfall-20261229.html) · Tributary routing · 2026-12-29 · completed

An independent rain reconstruction points to missing and mistimed storms.

## Question

What would the same response have done with a better indication of the storm total, timing and precipitation phase?

## Method

On the older six rain issues compare mapped GEFS control against independent daily Daymet estimates from the same three sampling points per basin as the historical fit. Keep these later estimates strictly as hindsight diagnostics. Re-run unchanged linear and reservoir responses with independently prescribed daily weather, with each storm total held and timing swapped, and with temperature-based freezing. No supplemental future weather in any submitted forecast.

## Measured

Use only the earlier January–February 2023 and November 2024 development periods. Compare complete daily windows with known limits of the first partial day. Record supplied rain, peak shifts, errors and station differences. Do not label a hindsight rain perturbation as a forecast.

## Results

On the November 11 issue GEFS supplied 48, 43 and 55 mm to Cow, Cottonwood and Battle. A later three-point Daymet sample indicated about 332, 294 and 323 mm respectively. In the three November cases, replacing both depth and timing lowered linear RMSE from 151 to 69 m³/s.

On the three earlier winter cases, keeping forecast amounts but imposing later storm timing lowered the same error from 160 to 115. Supplying later amounts while preserving forecast timing worsened the result to 164. The corresponding wet soil response also benefited from the timing substitution.

## Physics

These contrasts isolate sensitivity to weather information, conditional on the assumed Daymet sampling and discharge model. They do not distinguish precipitation phase, storm shape and catchment storage perfectly.

## Prediction

Only forecasts with issued weather qualify. All substitutions use later observations and are hindsight diagnostics.

## Decision

Test spreading the issued rain pulse without using future observation data. No forecast score or default change.

## Limitations

Sturgeon 2.1.3 research. The Jan–Feb 2023 and November 2024 issues already evaluated upstream are development. Additional December 2023 and January–February 2024 windows are a precommitted test of transfer after a code lock, exploratory in any year previously studied. Exclude 2025 and protected dates. Use pre-2023 discharge relations. 12 UTC nominal forecast, 20 h publication allowance, no measurements after 10 UTC on issue day. Public archives cannot establish actual live receipt. No changes to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_route.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-route-rainfall-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-route-rainfall-20261229.json)
