# Do the summer water levels arrive an hour early or late?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tide-clock-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The summer CSV readings were shifted by an hour in our research comparison. After matching observation clocks, the model still brings the tide to the gates roughly 20 to 38 minutes early.

## Question

Could different clock conventions explain why late-summer stage errors are larger than November errors?

## Method

Compare observed semidiurnal phase from the same station windows to NOAA Port Chicago in GMT. Test both CDEC clock interpretations without using the solver to pick one. Compare the untouched solver phases separately.

## Measured

Report amplitude, delay, residuals and seasonal changes. Use supported half-hour timestamps only with at least 400 pairs and require consistent evidence at Collinsville and at least one marsh station.

## Results

Against NOAA Port Chicago the seasonal jump in measured 12.42-hour peak delay at Collinsville fell from 59.8 minutes to less than one minute. At Roaring River and National Steel it fell from about 55 minutes to under five minutes.

With the original clock the modeled tide on the river side of the gates led Roaring River by 82–86 minutes in the four summer-clock starts. With corrected observations the lead is 22–26 minutes. The two standard-time runs keep their 25–32 minute lead.

At National Steel the modeled tide leads by 22–38 minutes on the verified clock. The follow-up pressure-path study will check how much of that error arrives from farther downstream.

## Physics

Three stations see the same seasonal clock change relative to NOAA in explicit GMT. After correcting the comparison there is still a physical or spatial discrepancy to trace.

## Prediction

This check used reconstructed water levels with observed inputs. The separate source-label audit found no reason to change the forecast archive's JSON clock.

## Decision

Use the verified JSON readings to recheck gate results. Keep both clocks for the operating spreadsheet and leave the model and forecast times unchanged.

## Limitations

Six development periods cannot separate all seasonal effects. Different vertical datums, instruments and tidal propagation can affect stage. No direct gate log clock is inferred from this comparison.

## Reproduction

Use clocks.md and the original gate controls. Run gate_clock.py gauges, gate_clock.py model and then recheck.py prepare for the verified clock.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed the independent seasonal check and retained both the original and corrected model comparisons.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tide-clock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-tide-clock-20261229.json)
