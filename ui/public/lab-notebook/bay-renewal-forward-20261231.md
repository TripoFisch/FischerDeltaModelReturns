# Will the small early temperature gain repeat in a new publication?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-renewal-forward-20261231.html) · Forecast verification · 2026-12-31 · running

The December 31 run was published at 06:37:35 UTC, but the nominal forecast clock was 04:45 UTC. At 06:41:42 UTC the temperature test locked 855 future site and time pairs at nine stations. The Exploratorium instrument lacked earlier support. The first valid time was 06:45 UTC.

## Question

Does the signed, one-tidal-day temperature adjustment improve a later issue without making Alameda worse?

## Method

Take the first paired Bay publication captured by the registered 06:20 UTC archive on December 31. Use only the live issue and the frozen geometry from 01:15 UTC. Reuse the exact earlier-receipt, station identity, common target and graph support checks from bay-issued-memory. Carry out the original shared rule from bay-thermal-renewal without fitting. Keep all prediction rows private. Record a digest, issue, publication, support and file count. Refuse a replacement if any output already exists.

Lock before scoring. Exclude all historical targets and all targets at or before the actual lock time. Compare with the published release and holding the last available earlier reading on matching timestamps and known units. Keep lead days measured from original publication, separate the first 48 hours, days 3–7 and 8–14, and retain Alameda as a separate early control. Under 18 hours of timestamp support in the first two days at a gauge is insufficient for a station conclusion. Require improved first-two-day equal-station RMS against both controls, no site more than 5% worse, and no degradation on late days. One new issue is a check, never sufficient for general promotion.

## Measured

Clock and receipt integrity, time support, frozen forecast counts, future matched station errors in degrees Celsius.

## Results

The December 31 run was published at 06:37:35 UTC, but the nominal forecast clock was 04:45 UTC. At 06:41:42 UTC the temperature test locked 855 future site and time pairs at nine stations. The Exploratorium instrument lacked earlier support. The first valid time was 06:45 UTC.

The original files were indexed after publication. No later sensor data were inserted into the issue. The archive digest is 5a36526407536c442e55704966b0ece95996a92e7e19717fa0341c1d6f0dc2be.

Nine temperature sites, 855 forecast values. None of the exact target times had a subsequent measurement in the 07:15 UTC archive. Keep this study open.

At 12:15 UTC three of nine stations had one or two eligible temperature readings. Only five pairs were available and no station qualified for the full test.

## Physics

Diagnosis pending.

## Prediction

Pending independent measurements. Counts describe support only.

## Decision

Leave all operating forecasts and scores unchanged.

## Limitations

Measurements for this issue have not matured. The frozen proposal is separate from operational forecasts and may lack earlier station support.

## Reproduction

Run lock.py with the paired issue capture directory, the 01:15 native geometry root and a fresh output path before scoring. The historical check used an older ledger and did not write a seal.

Run sealed_forecast_pairs_20261231/sealed_pairs.py PRIVATE_STUDY_ROOT OBSERVATION_FOLDER NEW_REPORT with the original locked predictions and a separately timestamped monitor export. Verify the stored seal against lock-receipt.json. Retain unmatched and provisional counts. The files under the private root never change.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · An earlier, unrelated issue exercised admission and all 14 lead days with no verification observations. The capture checksum, clock and unique-target guards are required on the new issue.
- 2026-12-31 · The December 31 run was published at 06:37:35 UTC, but the nominal forecast clock was 04:45 UTC. At 06:41:42 UTC the temperature test locked 855 future site and time pairs at nine stations. The Exploratorium instrument lacked earlier support. The first valid time was 06:45 UTC.
- 2026-12-31 · The evaluator reread the original receipt and predictions, rejected unconfirmed observations, and returned identical results twice. Four constructed tests passed. Nine temperature sites, 855 forecast values. None of the exact target times had a subsequent measurement in the 07:15 UTC archive.
- 2026-12-31 · Recorded early observation coverage only. Retain all forecasts as originally sealed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-renewal-forward-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-renewal-forward-20261231.json)
