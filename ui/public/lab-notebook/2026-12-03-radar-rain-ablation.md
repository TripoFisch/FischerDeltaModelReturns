# Does hourly radar rainfall improve storm runoff?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/2026-12-03-radar-rain-ablation.html) · Weather and runoff · 2026-12-03 · completed

Hourly MRMS rainfall increased runoff RMSE in both tested wet periods. Better rainfall detail did not cure the runoff model's excessive response.

## Question

Does resolving rainfall within the day improve Dry Creek runoff with the existing curve-number model?

## Method

Compared Stage IV daily rain, MRMS daily rain, and the same MRMS rainfall at its native hourly resolution over November 18–23 and November 29–December 3.

Held the 843 km² virtual catchment, curve number 77, unit hydrograph and ten-day initialization fixed. Daily and hourly MRMS cases used exactly the same daily rain depth.

Scored all cases against the same accepted hourly USGS 11329500 observations; kept missing observations out of all cases.

## Measured

Rain depth, observed support, flow RMSE and MAE, paired-hour runoff volume and peaks. Retained 216 native MRMS hours with source receipts and coverage.

## Results

First window: RMSE was 63.15 m³/s for Stage IV, 63.94 for daily MRMS and 67.26 for hourly MRMS. Hourly MRMS improved MAE from 44.59 to 34.20 m³/s, while RMSE and peak error worsened.

Second window: RMSE was 3.08, 3.27 and 4.59 m³/s respectively. Hourly MRMS runoff volume was about 39 times observed volume.

Only 75 of 120 gauge hours supported the first comparison; all 96 supported the second. Reported volumes are on matched hours, not complete totals for the first storm.

## Physics

Finer rainfall timing is represented, but the model's losses, storage and drainage are still inadequate. Resolution alone is not a physical validation.

## Prediction

No gain in the primary RMSE comparison in either period; one first-window MAE improvement does not reverse that conclusion.

## Decision

Keep MRMS for opt-in experiments. Improve runoff losses and storage before promoting higher-resolution rain.

## Limitations

Retrospective later-retrieved rain and provisional flow data do not establish issued-forecast performance.

The virtual catchment and missing storm-onset observations limit interpretation.

## Reproduction

Use the fixed plan and commands in tools/validation/storm_runoff/README.md with the native MRMS and Stage IV archives; compare all cases on the original common observation mask.

## Record history

- 2026-12-04 · Retrospective notebook write-up from the existing report and retained evidence. The experiment date and any original frozen declarations are separate from this write-up; no new run is claimed.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/2026-12-03-radar-rain-ablation.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/2026-12-03-radar-rain-ablation.json)
