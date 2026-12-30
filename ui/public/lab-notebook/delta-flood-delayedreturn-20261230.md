# Can slow return flow keep a bank wet after a flood?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-delayedreturn-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Slower return reduced some overestimates. One setting improved the majority shoreline and worsened the stricter shoreline on the same day.

## Question

Does lagged exchange between soil water and floodwater improve New Hope drying estimates over instant exchange and surface loss alone?

## Method

Assume a linear change in reconstructed water level only between earlier pictures to estimate the earlier bank release. Predict subsequent release with first-order exchange, one capped net withdrawal and exact volume checks.

## Measured

Report both net rate estimates and held spatial half errors at the next broad-coverage view, plus shorter numerical steps and final storage.

## Results

At fixed removal the 1 m, 15% soil example gave 267 majority errors on 22 April with instant return, 206 with a seven-day return time and 167 with 28 days. Surface-only storage had 153 errors.

When extrapolating an earlier net loss, the 28-day setting improved 22 April from 172 to 158 majority errors but raised the 90% errors from 172 to 215. No setting passed the joint comparison.

Across the soil and surface studies 1,536 storage checks closed within 0.000001 m³. Repeating 648 delayed calculations with 45 minute steps changed 46 counts by at most three cells. The largest predicted level change was 2.09 cm.

## Physics

A bank can continue releasing water after the adjacent surface falls. The lag delays this source, so an earlier net release estimated from the visible footprint alone may differ from total withdrawal.

## Prediction

Historical diagnostic using earlier Landsat images and modern terrain. No forecast, independent production benchmark or competitor was scored.

## Decision

Do not adopt a lag or a fitted pump rate. Seek measured groundwater and surface changes during active drainage.

## Limitations

Exchange is constrained to a receding surface with no independent groundwater gradient. Each pair starts at equilibrium and the earlier change in level is assumed linear.

The three lag scales are scenarios. The experiment uses overlapping images and cannot identify a characteristic return time.

## Reproduction

Use the offline steps in tools/validation/delta_flood_storage_20261230/README.md. The replay requires the previously checked New Hope image and terrain caches. Six numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered the delayed return experiment before running either soil storage scenario.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All six result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-delayedreturn-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-delayedreturn-20261230.json)
