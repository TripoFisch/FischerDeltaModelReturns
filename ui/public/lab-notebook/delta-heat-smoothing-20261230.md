# Does uncertainty in travel time blur rapid temperature changes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-smoothing-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Using a one-day spread in the slow part of the forecast narrowed errors in both temperature and one-day changes. The wider travel-based estimate lost too much detail in the strongest events.

## Question

Can averaging nearby arrival times preserve the temperature level while improving one-day changes?

## Method

Average nearby predicted arrival times around the original forecast time. Use a symmetric exponential filter with the modelled hours in channels at day seven as its nominal standard deviation. First apply it only to the slowly changing part of the forecast. Compare applying it to the whole series and using a fixed 24-hour spread in the slow part.

Extract the slow component with a centred 25-hour mean. Fade in the difference over the first 25 forecast hours. Use only forecast values available to each historical simulation. Restart neither gauge nor model clocks.

## Measured

Compare 50,345 common measured quarters, 46,089 paired 24-hour changes and 39 strongest events. Weight each site equally per date and weight each of the seven dates equally. Use the earlier fixed projection as the direct control.

## Results

The earlier point estimate gave 0.5466°C temperature error and 0.2553°C error in one-day changes. Smoothing the slowly changing part over the channel time gave 0.5443 and 0.2584°C. Smoothing the entire forecast gave 0.5635 and 0.2542°C.

With a 24-hour spread the errors were 0.5439 and 0.2514°C. It predicted the correct direction on 26 of 39 strongest days. The forecast peak was within one day 14 times. The earlier projection got 28 signs right and 13 dates within one day.

The one-day rule passed the event check against the corrected channel simulation and holding. But it improved absolute temperature on only four starts each against the earlier projection and holding. The wider slow rule beat holding on five dates yet predicted only 24 strongest-event signs correctly.

## Physics

The wider filter reduced the magnitude of abrupt changes. Keeping the faster component preserved more of the measured variation than smoothing everything.

## Prediction

One-day smoothing passed the event test but failed the full temperature comparison. A smaller mean error does not remove the problem with the direction and timing of large changes.

## Decision

Retain the one-day spread as a comparison. Test it together with the transport of sunlight while preserving the event and level requirements.

## Limitations

A mean channel time is not a measured spread of arrival times. Symmetric averaging is a forecast sensitivity test. It cannot represent actual propagation or provide evidence of a clock offset.

The seven development dates and historical thermometer records were reused. Instrument error may exceed some of these small differences.

## Reproduction

Run check_public.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered three timing-spread controls and the level and event checks before evaluating them.
- 2026-12-30 · Both travel-time alternatives and the daily control were scored without changing clocks. No combined test passed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-smoothing-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-smoothing-20261230.json)
