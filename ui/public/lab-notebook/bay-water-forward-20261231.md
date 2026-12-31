# Will the local water cycle beat the next two weeks of the issued forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-water-forward-20261231.html) · Forecast verification · 2026-12-31 · running

Two-week temperature and salt trials were frozen before the verification period. No skill result is available yet.

## Question

Will the China Camp salt signal repeat independently and transfer to First and Second Mallard?

## Method

Before 06 UTC December 31 seal the 01:15 public Bay temperature and salt forecasts, Sturgeon Delta salt and temperature at First and Second Mallard, and the same-issue hold. Apply the four-frequency local fit from bay-quality-inheritance to previously published data before 01:15 only. If the earlier series is unavailable, mark the primary method missing. Freeze a separate same-issue baseline-history fit using the publication timestamp as the last receipt time. Keep those scores separate. Transfer the local cycles into the marshes as a station-only test. At Bay stations also retain the source and temperature blend, changing only the extension.

Measure the same targets from 06 UTC December 31 to 06 UTC January 14, limited to 14 days after actual publication. Require exact reading times and source IDs. Label partial windows, report days 1–2 separately from 3–14 and report each day. Hold suggestions until after all targets and a full later day for delayed readings. Require each of days 3–14 and at least 80% coverage plus improvement over issued and hold at both the original and at least one transfer site. Any extra missed thermal windows at China Camp block a temperature change. The forecast seal must contain hashes for all methods, clocks and sites. No public score is replaced.

The supplement applies only where a same-issue history includes the exact cycle and the publication fit is absent. Omit that reading before making a strictly pre-cycle fit. Do not replace any original forecast or alter the prior-issue test.

## Measured

Station-level salt and temperature RMSE, coverage by lead day and missed thermal windows.

## Results

The first reconstruction stopped on out-of-domain lead times before writing anything. The correction leaves every original value before source handoff in place. The primary archive was sealed at 05:22:52 UTC for 18 station series and reproduced byte for byte.

Sixteen series qualified for the earlier-station fit. Only nine supplied the additional publication fit because a timestamp exactly at the cycle fails its strictly earlier guard.

The supplementary input at 05:23:45 UTC added seven independent publication fits. Both seals reproduced byte for byte. Three synthetic scoring tests passed. No future score is claimed.

At the December 31 12:15 UTC check, 9 of the 18 main series had two exact matches each. The other nine had none. Seven additional starting estimates each had two matches. They reuse some instruments.

## Physics

Diagnosis pending.

## Prediction

Evaluation pending.

## Decision

Keep both archives separate and retain the original forecasts until prospective measurements support a decision.

## Limitations

The 06 UTC start occurs after the public issue. Its first and last days are shorter. This prospective test is not a new public run.

Marsh temperature forecasts may not exist at every required timestamp. No in-filling.

## Reproduction

Run seal.py STORE PRIMARY then supplement.py STORE PRIMARY SUPPLEMENT on the archived input. Existing files are verified without rewriting. The public receipts retain method and input hashes, while the numerical trials remain in private folders forward-0600 and supplement-0600.

Run verify.py ROOT MONITOR_DB NEW_OUTPUT ASOF_UNIX_SECONDS. ROOT contains both sealed folders. Use the original measured station store for the final check, with a complete 14-day record. Test the timing and coverage rules with test_water.py.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Before the start of the forecast test, register a separate supplement for missing publication fits only. Remove the exact-cycle reading and use the unchanged equation. Preserve the earlier archive, report and score the supplement separately.
- 2026-12-31 · Second receipt sealed before the test window. Verified both numerical archives and the scoring controls.
- 2026-12-31 · Recorded early observation coverage only. Retain all forecasts as originally sealed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-water-forward-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-water-forward-20261231.json)
