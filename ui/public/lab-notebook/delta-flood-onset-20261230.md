# Do the Woodland floodway shapes transfer to later field surveys?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-onset-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

No single-channel visit in the later survey archive tested floodway activation. All seven broad measurements had multiple simultaneous records.

## Question

Can a rule from ten historical visits predict width, section area and velocity at known discharges in the project's open channel-development years?

## Method

Freeze 1998, 2006 and 2011 training sections. Evaluate USGS Woodland field geometry from 2015–2023, inside the ten-year development interval specified by channel_hinge. Exclude 2024 and later. Compare exact same discharges and quality classes.

## Measured

Retain date coverage, component identities, prediction errors, bank crossings, uncertainty screens and all adverse results.

## Results

There were 76 measured sections, 69 distinct measurement times and 66 field visit identifiers at Woodland in 2015–2023. Of 62 single-channel measurements, four reported 0.00 velocity. The 58 positive-speed cases were all narrow.

Refitting the current code on ten historical visits gave 38.81 m width, 52.18 m² area and 0.128 m/s velocity errors on the narrow measurements. Direct interpolation gave 12.62 m, 31.87 m² and 0.033 m/s. Only nine cases fell within the historical flow range.

The smooth width transition averaged 12.85 m error. It could not be evaluated on actual flood onset with single sections alone.

## Physics

The assumed distinction between a low channel and a wide floodway requires preserving simultaneous paths.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Retain the failed support check. Investigate the adapter and paired measurements separately.

## Limitations

The added records are channel-development observations. Some may have informed prior engineering. Known discharge is an input to geometry, not a forecast.

No broad test case remained under the initial single-section rule.

## Reproduction

Follow README.md in tools/validation/delta_flood_onset_20261230. Fetch the channel and visit records, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all nine result files.

## Record history

- 2026-12-30 · Registered with 10 earlier visit outcomes known before downloading any new channel observations. Existing production fits and reports may already use the development interval.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 91 ambiguity, 650 geometry and 70 split checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-onset-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-onset-20261230.json)
