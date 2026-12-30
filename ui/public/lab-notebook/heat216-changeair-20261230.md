# Do the missed daily changes follow the same errors in the measured air?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeair-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

At ten gauges the missed change in water temperature tracked air temperature error on the same day more strongly than on the preceding day.

## Question

After removing each launch average, do weather errors or water timing account for more of the error shared across thermometers?

## Method

A thermally inert reach adjusts to sustained errors in air temperature. Its daily water change may therefore track a full day of air error more closely than the difference between consecutive days. But a missed front can create an error in both terms, and upstream signals can synchronize thermometers.

## Measured

Recheck the seven historical 2026 launches through 334 hours at the first six and 332 on 19 November. The original six gauges supplied 50,345 readings and 46,089 exact 24-hour pairs. The added ten supplied 18,031 readings and 16,612 pairs. Five further gauges with 12,884 readings are reported separately.

## Results

Registered before comparing these estimates.

The air and water records overlapped on 86 days across seven launches. The squared mean error across gauges accounted for 66.9% of daily squared change error in the ten-site group and 77.4% at the earlier six. These fractions refer to daily averages of matched changes.

After removing the average for each launch, the ten-site mean error correlated 0.688 with air error on the same day, 0.333 with that on the preceding day and 0.443 with the change in air error. The same-day correlation at six gauges was 0.761. Removing one launch gave ranges of 0.616 to 0.716 at ten and 0.711 to 0.792 at six.

The ten-site correlation was 0.565 within week one and 0.711 later. Tightening the weather-time tolerance from half an hour to 15 minutes kept the whole-window value at 0.688.

## Physics

An incorrect regional air temperature would affect many thermometers at once. Water movement and wind errors could produce a shared signal too. Many readings were made several hours apart or at different points in the region.

## Prediction

These are associations with later air measurements. They cannot correct the same forecast. The correlations themselves cannot prove the mechanism or the sign of a useful adjustment.

## Decision

Investigate alternative regional air forecasts on the already issued weather clocks before changing the thermal response.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The complete subset of additional thermometers has only five gauges. Their repeated observations within a forecast are correlated. Treat the difference of two gauge readings as another uncertain measurement. Tiny numerical differences can be much smaller than sensor uncertainty.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changeair.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:39:17.494807+00:00.
- 2026-12-30 · Investigate alternative regional air forecasts on the already issued weather clocks before changing the thermal response. Recorded at 2026-12-30T18:41:25.302363+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeair-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changeair-20261230.json)
