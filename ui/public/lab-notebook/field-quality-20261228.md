# Would uncertainty or a failing instrument change the conclusion?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/field-quality-20261228.html) · Delta salinity · 2026-12-28 · completed

Missing records, isolated jumps, flat readings and calibration uncertainty were checked without changing the raw scores.

## Question

How sensitive are the Bay results to missing readings, one-point spikes, sensor placement and sustained calibration error?

## Method

Inventory station qualifiers and availability from the original stores plus USGS status and publication clocks. No interpolation over missing targets. Flag only single-sample reversals with both adjacent changes above six robust step scales and neighbors within two scales. Also count uninterrupted constant runs of four hours or more. Evaluate the same pairs without suspect samples as a sensitivity check. Use both coherent plus or minus 3 and 10 percent conductivity offsets and adversarial bounded errors for the difference in mean squared error. For discharge allow the reported value to span one adjacent 15-minute sampling interval on crossing times. Check the bank against a whole-section estimate. Label uncertainty scenarios separately from instrument specifications. Test the two starting gauges separately for sensitivity to signed reading offsets.

## Measured

Retain every raw score. No flag automatically disqualifies a gauge or rescues a failed method. Downgrade fragile gains and report ambiguous signs where appropriate. Reserve claims of verified field improvement for independent data and station-specific uncertainty. Do not infer sensor accuracy from model residuals.

## Results

The six windows had 295,561 paired quarter hours and 50,503 missing. The independent screen marked 2,318 isolated jumps and 8,302 readings in flat runs. These are possible issues, not confirmed faults.

The original two-gauge gain changed from 0.996% to 0.989% after screening. Under pointwise 3% shifts of the verification readings, 66 of 92 changed comparisons were robust wins and 17 robust losses.

No site-specific certified uncertainty or simultaneous second conductivity record was available for the core gauges.

## Physics

Calibration, timing, missing data and channel representativeness are different uncertainty sources.

## Prediction

The unfiltered set remains the main comparison.

## Decision

Keep raw and screened results together. Obtain calibration, position and reporting records for a prospective test.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the verified west_start.py baseline (bay_west_delta_20261228, bounded arm, notebook 8ff59f8e). Lock receipts and historical measurements for 2026 Aug 19, Sep 3, Oct 3 and 18, Nov 2 at 08 UTC for 336 hours and Nov 19 at 12 UTC for 332. Eight stations excluded from corrections. Development windows already seen. Leave the protected reserve untouched. Historical forcing can include later reconstructions. Starting observations stop at issue. No matched DSM2 conductivity forecasts. Local research only.

Input errors and errors in the evaluation record have different effects. Scenarios are not confidence intervals.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Keep raw and screened results together. Obtain calibration, position and reporting records for a prospective test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/field-quality-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/field-quality-20261228.json)
