# Which rate changes would survive the precision of field pump measurements?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-precision-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Aggregate drainage reversals do not reliably identify a change in a contributing pump.

## Question

Are small reversals in the independent Twitchell record distinguishable from metering uncertainty, and do they identify a change in a contributing pump?

## Method

Use only the previously opened 1994 and 1995 USGS Twitchell weekly table. Rebuild consecutive east and west volumes and elapsed time using its prior source and exclusions. Retain zero volumes and complete intervals crossing missed observations. Repeat separately on 5 to 9 day intervals with no gaps across comparisons. Classify rising and falling changes and strict reversals on adjacent triples. Bound the combined change under independent two per cent perturbations, under constant component calibration error throughout the record, and under independent half-day clock shifts at each dial time shared by adjacent intervals. Test interval closure analytically and on the uncertainty corners.

Compare observed arrows with actual recorded zero to positive and positive to zero changes of the east meter. Count apparent reversals with the same east activity throughout. Report both cancellation of opposing component changes and invisible switches. Split by season and test robustness of the count under the observed instrument range. The actual observation time may be more precise than the half-day sensitivity.

Separately express the precision needed to resolve each earlier New Hope change as a hypothetical threshold for directly measured interval means. Do not assign Twitchell instrument error to an image, local pump, or model. Compare magnitudes only.

## Measured

Check how far aggregate volume changes alone imply a real transition and what paired records would be needed to interpret apparent changes at New Hope.

## Results

Sixty-six USGS Twitchell time intervals gave 65 adjacent changes and 29 strict reversals. Eighteen reversals had the same east-meter activity throughout. Five of 12 changes between zero and positive east volume opposed the direction of the total.

The components changed in opposing directions in 28 of 65 comparisons. Independent ±2% meter perturbations left 19 reversals unambiguous, or 18 on the regular subset. Combining those perturbations with half-day uncertainty at each shared reading time left no guaranteed reversal.

At the much larger New Hope rates, hypothetical independently measured interval means would need relative errors below approximately 1.17% or 1.25% to resolve the two respective April signs. These are requirements on an imagined direct measurement.

## Physics

Separate contribution measurements, common timestamps and shared systematic errors matter. A change in combined discharge can occur even with the same set of active outlets.

## Prediction

The study compares historical development records and explicit sensitivity cases. Issued forecasts and competitor models were outside this test.

## Decision

Preserve individual timed measurements. Do not infer an operating switch or import the meter error specification into an image.

## Limitations

The east and west meters total routine agricultural drainage, with unknown start and stop times. These periods are a mechanism control and are not a New Hope boundary condition or a direct emergency analogue.

The farm record gives integrated volumes, not pump duty cycles. The timing uncertainty is a stress test and the meter accuracy specification is not a calibration of New Hope.

## Reproduction

Use the New Hope terrain, public weather and historical event inputs and the separate Twitchell meter files documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_outlets_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:42:48.724533+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:58:28.530350+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-precision-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-outlets-precision-20261230.json)
