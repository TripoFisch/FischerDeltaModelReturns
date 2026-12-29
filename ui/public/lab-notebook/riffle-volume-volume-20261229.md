# Is more water in transit than assumed?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-volume-volume-20261229.html) · Travel-time hypothesis at Robinson Riffle · 2026-12-29 · completed

The diagnostic implies a larger active volume than the earlier shallow example.

## Question

Does the earlier observed lead suggest more thermal storage than a 0.6-metre reach?

## Method

Use eleven hours times the median positive sum of hatchery and barrier flow in the 39 starting states of the earlier summer 2024 comparison. Convert to a nominal equivalent depth over the prior 0.35 km² scenario. Check the volume-derived delay and variability against the earlier shallow estimate and the full archive of held-out year transfers.

## Measured

Report volume, nominal depth and lead distribution. A lag selected from gauge changes cannot determine cross-sectional storage. Require nonnegative interpolation weights and an invariant response when all source water is constant.

## Results

The 39 initial flows in the first 2024 summer had a median of 24.703 m³/s. Eleven hours at that rate gives 978,235 m³ and a nominal 2.79 m depth over 350,000 m².

The median delay was 11.81 hours in autumn 2024 and 13.57 hours in 2026, compared to 2.53 and 2.91 hours at the earlier assumed depth. Constant histories remained invariant within 1e-10°C.

## Physics

This calculation cannot distinguish flow-through volume from forcing patterns shared between the gauges.

## Prediction

Timing provides a testable scale. Its physical interpretation remains uncertain.

## Decision

Retain the measured lag for sensitivity analysis only.

## Limitations

A 2024 early-summer timing diagnostic gave an eleven-hour lead from hatchery to riffle. Use only that estimate and the median positive initial flow for those 39 starts to specify effective volume. Freeze before evaluating the new projection. Use the same public and previously studied instruments and dates, five autumn periods, no new requests or 2025 observations. The earlier 2021–22 periods lack issued weather inputs in this archive. The diagnostic does not establish real geometry or a travel time.

The effective volume comes from a timing association. Surveyed depth is unknown. Some temperatures were previously studied. Air forcing differs between the earlier and later archives.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the original study archives, weather and water data.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-volume-volume-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-volume-volume-20261229.json)
