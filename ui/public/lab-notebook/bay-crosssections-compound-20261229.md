# Can one explicit flooded bench account for an overbank width jump?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-compound-20261229.html) · Field hydraulics · 2026-12-29 · completed

No proposed additional shelf cleared the training evidence threshold.

## Question

A rapid width increase can coincide with reduced mean depth. A positive local depth exponent cannot capture that effect. Can shallow floodplain flow be represented separately?

## Method

Fit the same integrated trapezoid with an additional horizontal shelf activated at level z. Add shelf width F, area F times positive excess depth and extra discharge proportional to F times excess depth to the 5/3 power. Test full floodplain conveyance, half conveyance and a storage-only shelf. Constrain the branch to activate between observed training-flow quantiles 0.35 and 0.85 with at least five observations on each side. Test three fixed split ranks 0.50, 0.65 and 0.80 and choose among supported ranks on training loss alone. At unsupported sites retain the simple trapezoid. Use a training BIC threshold of 10 with a three-parameter penalty over the trapezoid before adding a shelf. No selection by later site outcomes.

## Measured

Compare the identical measured sites and visits. Preserve unavailable fits, reverse and zero flows, conflicting visits, season, extremes outside calibration and method sensitivity separately. Require lower site-balanced RMS logarithmic and median absolute relative errors for area, depth and bulk velocity in both later years, no width regression, no site or extreme-flow regression over 5%, physically admissible response and grouped uncertainty excluding zero. A score requiring later field information is diagnostic only. No production change.

## Results

Each bench variant had 75 supported candidate split trials in development and 82 at the final fit. For normal conveyance, the strongest penalized gains were 6.65 and −2.79. The threshold was 10.

The best storage-only gain was 7.67 in development and 3.48 in the final fits. No additional shelf was retained at any site. All three variants therefore exactly used the strip control.

## Physics

Insufficient evidence for a fitted jump does not establish the absence of a real floodplain. A profile or surveyed bank elevation could constrain it.

## Prediction

The inferred shelf alternatives had no independent effect to score. The fallback performed worse than the existing control.

## Decision

Keep the full threshold. Obtain real profile information before proposing a different floodplain path.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-compound-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-compound-20261229.json)
