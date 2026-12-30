# Which forecast sample is needed for the end of day fourteen?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-bundletail-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The historical data bundle stops at forecast hour 342. Air and wind are instantaneous, so the eight-hour-old cycles need the next valid knot to reach day fourteen.

## Question

Do the missing meteorological hours come from the forecast product, its extraction window or an incorrectly interpreted interval?

## Method

Instantaneous wind and temperature samples require a bracket to interpolate. An accumulated or averaged field instead describes an interval ending at a timestamp. Neither kind licenses holding the final value forward as observed forecast support. The existing analysis uses the two instantaneous fields, with previously observed cloud and humidity cycles.

## Measured

Checked each saved field description at the last forecast knot, verified historical inventory completeness and compared a conservative interpolator against all interior air and wind quarters.

## Results

Registered before comparing these estimates.

All fourteen archived inventory pages are truncated after 390 entries, ending at the hour-342 index. The local data do not establish whether hour 345 was available at launch.

Every final surface index reports instantaneous two-metre temperature and ten-metre wind components. Its backward cloud average spans cycle hours 336 to 342. This interval cannot support a later time.

The six eight-hour offsets need at least 346 hourly values from cycle zero and a verified hour-345 knot to interpolate launch plus 336 hours. A six-hour offset needs only 343 values, but the archived water run stopped at hour 332.

An offline routine reproduced interpolation between the stored air and wind samples to within 1e-10 and refused the unsupported endpoint.

## Physics

The clock registered on the forecast is the time of the instantaneous air and wind samples. A trailing average is tied to a different interval. Neither extends the useful input duration by itself.

## Prediction

The historical extraction length, inventory page size and validation loop bound the evidence. This is separate from NWS operations.

## Decision

Preserve existing scores. Require a paginated or exact-key extraction with timely source and index evidence and an extra independent bracket when necessary. Keep unsupported water or weather marked as missing.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

A truncated inventory gives no evidence for or against publication beyond the last listed key. No new file was acquired.

## Reproduction

Run python -IB tools/validation/heat216_weather_20261230/audit_bundletail.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:10:25.707202+00:00.
- 2026-12-30 · Preserve existing scores. Require a paginated or exact-key extraction with timely source and index evidence and an extra independent bracket when necessary. Keep unsupported water or weather marked as missing. Recorded at 2026-12-30T17:22:10.157980+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-bundletail-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-bundletail-20261230.json)
