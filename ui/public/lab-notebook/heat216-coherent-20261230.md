# Can a basin-wide temperature change improve a local forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-coherent-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Daily changes moved together in recent measurements. Using that relationship to borrow forecast changes worsened the overall comparison.

## Question

If neighboring channels experience shared heating, should a thermometer retain its local cycle but follow some of the slower change predicted elsewhere?

## Method

Air, wind and sunlight can affect many reaches together. Where pre-issue daily changes track one another, forecasts that diverge too quickly may overweight local water renewal. This is a thermal-mode diagnostic and does not claim the channels share identical water.

## Measured

Pair exact quarter-hour temperature measurements from six Delta sites on seven historical development starts, August through November 2026. Compare the leading previous point method, the simulated channels and holding on the same observations.

## Results

Registered before comparing these estimates.

All 39 station starts had enough earlier history for the direct and delayed coherence checks. The historical-change forecast scored 0.54324°C overall, the delayed version 0.54326°C and the equivalent-depth change 0.54229°C. The previous point forecast scored 0.54180°C, holding the last value 0.84688°C.

The main calculation improved three dates and three stations. The largest losses were 0.0710°C on September 3 and 0.0318°C at TRN. Across the six stations, improvements in the three western sites did not carry over to the three eastern ones.

Borrowing all of the common change scored 0.56923°C. Borrowing half scored 0.52941°C, including 0.62364°C in week two. This last improvement reached only two station means and failed the omission checks. The sign of the primary comparison reversed at the +0.1°C offset.

## Physics

Short-term coherence does not establish a shared longer-term heat source. Tidal and daily cycles can produce similar pre-issue changes even with different later water inputs.

## Prediction

The half adjustment indicated a possibility for spatial sharing, but the original consistency test failed.

## Decision

Reject using recent timing agreement as a direct weight. Test how forecasts disagree and which water sources feed each reach.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

## Reproduction

Use the private reconstruction commands in the guide and check each source receipt. From the repository root run python -I tools/validation/heat216_margin_20261230/judge.py coherent to recheck paired reductions, control errors, omissions and decision gates using the public evidence.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T15:23:09.669795+00:00.
- 2026-12-30 · Reject using recent timing agreement as a direct weight. Test how forecasts disagree and which water sources feed each reach. Recorded at 2026-12-30T15:26:32.122987+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-coherent-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-coherent-20261230.json)
