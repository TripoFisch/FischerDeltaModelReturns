# Wax Lake and Morgan City at high flow

The [protocol](protocol.md) and [selected change](selection.md) precede
the new checks. [The results](fork.json) pass all the limits. Use the
new sections for runs beginning in 2024 or later. Preserve the earlier
route length and sections for the floodway replay.

The old approach stored water along 99.9 km of channel. We use 59.3 km
as an effective hydraulic length across open water. Below the Wax Lake
gauge the fan now includes the conveyance of shallow parallel paths.
This represents secondary channels with a single effective cross section.
Neither length nor width is a new survey. The solver still computes the
split at every step without using outlet observations as inputs.

## Checks against USGS gauges

Of 16 new periods, 15 met the coverage rule. December 2024 fell short.
The 209 usable days include 98 days in nine periods with combined mean
flow of at least 8,000 m³/s. On those days we matched 9,116 quarter hours.
The table shows root mean square errors on the same observations.

| High-flow check | Before | After |
| --- | ---: | ---: |
| Wax share of daily discharge, percentage points | 6.48 | 3.70 |
| Wax Lake, m³/s | 576 | 301 |
| Morgan City, m³/s | 793 | 558 |
| Both outlets combined, m³/s | 494 | 457 |
| Wax Lake level, m | 0.317 | 0.092 |
| Morgan City level, m | 0.314 | 0.217 |

The share error fell in all nine high-flow periods. Wax Lake still
received too little flow on average, a deficit of 219 m³/s compared with
546 before. Across the 209 days the share error fell from 6.30 to 3.74
points. The earlier 83-day check had a 2.6% increase in combined flow
error. Morgan City flow error rose 2.9% and 2.5% in the two December
checks. These regressions stayed within the 5% limit. The fork imbalance
stayed below 0.000001 m³/s. The 2011 diversion replay produced the same
[record](../twentysecond/event.json).

## Reproduction

Use the [previous inputs and setup](../twentysecond/README.md). Include
commits `a614481d`, `46415202` and `df09266a`. Fetch the additional
responses or use a saved copy matching the hashes in `fork.json`.
Agencies can revise provisional series. Run from the repository root.

```sh
review=tools/validation/scorecard_20261225
p=$review/twentythird
export PYTHONPATH="python:$review:$review/twentieth:$review/twentyfirst:$review/twentysecond:$p"
d=$FDMR_EVIDENCE_ROOT
python "$p/freshet.py" "$d/fork"
python "$p/validate.py" "$d/fork" /tmp/fork.json
python "$review/twentysecond/event.py" "$d/inputs" "$d/extra" /tmp/event.json
```

`fork.py` regenerates the regional geometry from the prior commit.
The validation checks the active file against that transformation.
