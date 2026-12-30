# Sturgeon 2.1.5 · Floodplains, water quality and forecast checks

30 December 2026 · [Nine regional maps](https://tripofisch.com/sturgeon/) · [Measured comparisons](https://tripofisch.com/sturgeon/scorecards/2.1.5.json) · [Lab notebook](https://tripofisch.com/sturgeon/lab-notebook/)

## What to try

Open the [Bay–Delta map](https://tripofisch.com/sturgeon/bay-delta/) and check the issue time. Select water temperature or suspended sediment. Sturgeon now carries both on its own Delta flows when the inputs and conservation checks permit. An older cycle can lack either field. Each value describes a channel average. A separate local calculation at instrument positions stays in the research archive.

Wet ground is visible where the model stores water, even outside the permanent shoreline. The viewer uses cell area, water volume and time. It hides water at depths of one centimetre or less. A dry cell and a missing measurement can look alike. The map cannot establish safe routes or flood boundaries.

On a regional forecast calendar, compare a forecast with the last reading or the original estimate. The display now keeps the two error bars on matched readings. Tidal scores have their own series. Combining the two archives recovered 21 station-days in four regions. Seven of eight tidal gauges contributed observations in the check. Istanbul had none. The [forecast check](https://tripofisch.com/sturgeon/lab-notebook/tidal-score-coverage-20261230.html) explains the gaps.

## What changed in the calculation

- Water entering a shallow or dry floodplain now follows the agreed opening flow. When the solver subdivides a step, water and tracers follow each accepted interval. In [100 controlled transfers](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-flux-20261230.html), 46 discrepancies became zero. The [New Hope check](https://tripofisch.com/sturgeon/lab-notebook/new-hope-display-20261230.html) tests drawing against known volumes. Real flood timing still needs field checks.
- Pump timing and daily file precision preserve small transfers. Missing pool and link intervals no longer move tracers using unsupported flow. Playing an animation or changing marker density no longer changes the [same seeded network spill](https://tripofisch.com/sturgeon/lab-notebook/delta-parcel-rng-20261230.html) under the same physical steps. Where bed exchange is unavailable the viewer labels the dissolved approximation.
- A live Delta run uses measurements through its printed issue time. California gauge recovery applies the same screening as regular requests. A late single-site reading can still be missed. OpenET retries use a limited request budget. Data availability and service access still matter. The issue cutoff cannot establish when an agency first delivered a revised reading.

## How close were the experiments?

The public regional report cards preserve the measured comparisons from 2.1.4. These research results are historical tests. They do not replace a forecast saved before its observations arrived.

| Check | What happened | What remains uncertain |
| --- | --- | --- |
| [Temperature](https://tripofisch.com/sturgeon/lab-notebook/delta-gauge-sensitivity-20261230.html) | Across 50,345 matched readings a weather trial scored 0.871 °C against 1.015 °C for the earlier fallback. Holding the last reading did better at 0.847 °C. | Instrument offsets can affect a small difference. The comparison does not establish day-14 skill. |
| [Suspended sediment](https://tripofisch.com/sturgeon/lab-notebook/delta-ssc-checks-20261230.html) | The model beat holding at three of five stations. Its average station root mean square error was higher at 4.37 versus 3.77 mg/L. | Turbidity was converted to estimated concentration. Sampling depth and channel position matter. |
| [Turner Cut](../tools/validation/delta_turner_pressure_20261230/README.md) | A pressure and storage trial reduced flow error from 43.33 to 39.30 m³/s. The current still ran the wrong way at 144 of 278 times during one rising interval. | The reversal was about 83 minutes early. This trial stays in the notebook. |

The [release comparison](https://tripofisch.com/sturgeon/lab-notebook/sturgeon-215-release-20261230.html) checks that all nine cards and earlier experiments remain available. No new head-to-head forecast win is inferred. See [the current model](current-model.md) and [next checks](release-next.md) for limits. Sturgeon is an educational model. Do not use it for navigation, emergencies, permits or legal decisions.
