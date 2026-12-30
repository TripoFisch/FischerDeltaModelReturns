# Does sharing slow temperature changes survive a different year and forecast method?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-transfer-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Sharing slow changes barely changed the older Delta forecast and made the rivers worse. The apparent Delta gain depended on one station.

## Question

Can the arithmetic operator developed on seven 2026 starts help the locked historical 2024 seasonal forecasts at the same Delta stations, and at other river sites?

## Method

Nearby channels may share slow changes forced by sunlight and weather. The earlier seasonal calculation already shares some solar information. Pooling its residual forecasts may therefore add little or even obscure real local signals.

## Measured

The registered 2024 plan supersedes the generic seven-start description. Replay 142 historical daily issues from July 1 to November 19 at 08 UTC, using six interior and six river stations. Root mean square error here uses daily means of matched hourly CDEC temperatures in degrees Celsius. Days require at least 18 common hours.

There were 11,104 eligible interior forecast days and 11,367 river forecast days across the launches. On day 14 there were 790 and 813 respectively. Each forecast is paired against the same observed hours, the earlier seasonal confidence estimate and holding the last reading.

## Results

Registered before comparing these estimates.

Of 805 interior station starts, 782 received an adjustment. Of 824 river starts, 812 received one. The unadjusted starts stayed in the comparison. The three controls matched earlier reports within 0.00000001°C.

Interior daily error was 1.00723°C before sharing and 1.00712°C after, against 1.28206°C for holding. Week two moved from 1.21427°C to 1.21343°C and day 14 from 1.34491°C to 1.34336°C. Removing BDL increased error by 0.01758°C against the unshared forecast. Only two of six interior station means improved.

Among river stations, sharing raised error from 1.07411°C to 1.08657°C against 1.45518°C for holding. Week two rose from 1.24209°C to 1.25941°C and day 14 from 1.32218°C to 1.34347°C. Three of six river stations improved.

The guarded solar estimate changed from 1.11906°C to 1.11655°C inside the Delta and from 1.23115°C to 1.23157°C in the rivers. It did not pass the geographic tests either.

## Physics

The seasonal estimate already uses common solar information. The results are consistent with overlapping information or genuinely different local responses. They cannot isolate which explanation dominates.

## Prediction

Arithmetic sharing failed both regional screens. A near tie in overall daily error masks worsening at individual sites.

## Decision

Reject portable application of the fixed sharing rule. Test separate responses and a way to abstain using prior completed forecasts.

## Limitations

The 2024 year was previously open for the earlier seasonal method. It is a separate historical check of the sharing rule. It does not test the 2026 hydrodynamic model in 2024. The later alternatives reuse this period.

Overlapping forecasts are correlated. The 14-day spacing check reduces overlap. Observation timestamps are available, but timely publication, revisions and sensor calibration uncertainty are unresolved. No comparable same-issue competitor was available.

## Reproduction

Use the 2024 commands in the reproduction guide from the repository root. Run python -I tools/validation/heat216_margin_20261230/audit.py to check the existing scores against prior station groups and all 14 lead days.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T15:31:15.979765+00:00.
- 2026-12-30 · Reject portable application of the fixed sharing rule. Test separate responses and a way to abstain using prior completed forecasts. Registered calendar applied in place of generic fields. Recorded at 2026-12-30T15:39:02.779579+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-transfer-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-transfer-20261230.json)
