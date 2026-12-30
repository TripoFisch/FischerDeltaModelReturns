# Does forecasting the supply of heat separately from local air improve temperature changes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changecross-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Keeping the original incoming trend helped daily changes but hurt the full temperature forecast at the newer ten sites.

## Question

Does the temperature signal transferred between channels benefit from a different weather assumption than the local channel?

## Method

The transferred trend contributed more of the net excess squared change error than the response to light and tide in the ten additional gauges. This could occur if weather regimes that improve regional mean temperature also drive changes that arrive at the wrong time.

## Measured

Recheck the seven historical 2026 launches through 334 hours at the first six and 332 on 19 November. The original six gauges supplied 50,345 readings and 46,089 exact 24-hour pairs. The added ten supplied 18,031 readings and 16,612 pairs. Five further gauges with 12,884 readings are reported separately.

## Results

Registered before comparing these estimates.

With original donor trends, fresh level and change errors at the ten sites reached 0.68634°C and 0.35199°C, compared with 0.67401°C and 0.35313°C for the paired weather. Joint launch wins fell from six to four.

Switching local and incoming sources gave 0.68496°C and 0.35298°C. The median across weather scenarios gave 0.68342°C and 0.35143°C. At the original six the median method reached 0.50545°C and 0.24453°C while the later week rose from 0.52490°C to 0.55136°C.

## Physics

The source switch preserved the receiving reach and used the local attenuation rate after every transferred increment. The method tested station temperature changes, not a different fluid pathway.

## Prediction

The median reduced daily-change errors at both groups. Its mean-level loss at the ten gauges, higher late errors at the original six and wide launch intervals prevent a general improvement claim.

## Decision

Reject the donor substitution. Retain the separation as a way to diagnose the part of each temperature forecast that comes from other channels.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The complete subset of additional thermometers has only five gauges. Their repeated observations within a forecast are correlated. Treat the difference of two gauge readings as another uncertain measurement. Tiny numerical differences can be much smaller than sensor uncertainty.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changecross.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:37:37.384170+00:00.
- 2026-12-30 · Reject the donor substitution. Retain the separation as a way to diagnose the part of each temperature forecast that comes from other channels. Recorded at 2026-12-30T18:40:51.616331+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changecross-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changecross-20261230.json)
