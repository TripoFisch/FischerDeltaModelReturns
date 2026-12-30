# Can historical California data extend the field test?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-support-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The state and federal records usually agree on height. They disagree often enough on discharge to affect the transition test.

## Question

Does the Yolo Bypass state discharge and level archive agree with paired approved federal observations closely enough to use a second set of overpass dates?

## Method

Use only the 38 existing January through May Landsat 8 and 9 opportunities and 14 field visits in the open 2017, 2019 and 2023 Woodland experiment. Request public CDEC YBY sensors 1 and 20 in event mode over one local day ending at the next midnight. Stop on rate limits. No requests to the federal observation API. Pin the earlier USGS archive and the state site metadata. Sensor 20 is the computed flow derived by the operator. It is not a direct measurement of independent total discharge.

Accept only blank, nonmissing state flags and correct units with positive or zero discharge. Require observations on both sides of the overpass within 30 minutes. Use exact samples directly. Compare fixed UTC minus eight hours and seasonal Pacific clock against the earlier approved federal instantaneous brackets. Report median absolute discrepancy, worst case, and the number of discharge decisions that change at 100 cubic metres per second. Compare with direct total field discharge and stage separately. Preserve differing quality classes and branch components.

For the proposed independent test, require at least ten common times across two winters. Require median absolute stage difference below 0.03 m, median absolute discharge discrepancy within 10 percent of max(10 cubic metres per second, approved value) and at least 90 percent decision agreement on a fixed time convention. Check whether that holds at both ordinary and flood flows. Keep any unconfirmed clock explicit.

## Measured

Primary fixed-clock comparison and alternative seasonal clock. No clipped or interpolated gaps greater than the stated bounds. Scored differences are retrospective. Preserve rejected data and comparisons even if the support requirement fails.

## Results

49 of 52 times could be paired, including 36 image times and 13 field visits. On the fixed clock the median height discrepancy was 6 mm and the largest was 16.3 cm.

Median discharge discrepancy was 7.07% of the approved record with a floor of 10 cubic metres per second. Four of 28 ordinary cases changed sides at 100 cubic metres per second. Ordinary agreement of 85.7% missed the 90% screen.

Mean absolute discharge discrepancy was 48.55 cubic metres per second, with a maximum of 849.51. Against field totals, median relative discrepancy was 11.04%, above the ten percent screen.

## Physics

Stage is directly related to access to the bank. A rating can translate similar heights into different reported flow.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Use fixed-clock stage as the primary conditional input and report the seasonal-clock alternative. Treat operator flow as a diagnostic grouping only.

## Limitations

Federal and state archives may share a gauge. A correlation is not independent confirmation of the physical measurement. The older survey locations, zero stability and changes in rating remain potential sources of error.

State and federal services may use the same instrument. Neither comparison establishes physical accuracy or an exact reporting clock.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:27:23.449568+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-support-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-support-20261230.json)
