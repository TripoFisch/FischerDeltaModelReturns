# What does the tide bring back to Bacon Island?

December 28, 2026 UTC. These are local diagnostics on the Sturgeon 2.1.3 controls. The public release and earlier predictions remain unchanged.

## The north end carries the excess

At the two ends of channel 106, the model carried water with excess conductivity in from the north and out to the south on every start. This held in each of the three groupings. Water remaining after pairing the two directions carried most of that signal. The paired exchange was more important upstream. On November 2 at junction 99, channel 117 supplied a positive excess even though water flowed the opposite way on average.

| Start | Bacon matched / possible | Model RMSE | Hold RMSE | Mean flow into north end (m³/s) | Paired excess | Residual flow excess | Total north | Total south |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sep 3 | 1,344 / 1,344 | 44.63 | 41.36 | 149.2 | 117 | 5,246 | 5,363 | −5,188 |
| Oct 3 | 1,343 / 1,344 | 192.55 | 100.80 | 88.8 | 430 | 16,906 | 17,336 | −17,132 |
| Nov 2 | 1,344 / 1,344 | 123.73 | 53.17 | 26.5 | 73 | 3,255 | 3,328 | −3,332 |
| Nov 19 | 306 / 1,328 | 171.21 | 19.72 | 74.6 | 175 | 12,749 | 12,924 | −12,920 |

Root mean square error (RMSE) is in µS/cm. Hold uses the last available reading. The final four columns give signed excess conductivity transport in (µS/cm)·m³/s, relative to the measured Bacon mean in each 25-hour block. Positive points into 106. Divide summed transport by elapsed seconds before rounding. The signs indicate a throughflow. Summing these two columns alone cannot establish a change in stored salt. The gauge is a benchmark and may differ from local concentrations for physical reasons.

## How to read the balance

An equal volume enters and returns in each direction when we set aside the smaller of the two volumes. Multiply it by the difference between inflow and return conductivity, each weighted by its own volume. Multiply the remaining signed volume by the donor conductivity in the direction of net flow. These two terms exactly recover signed raw transport. Subtracting the reference concentration times net volume affects only the residual term. The paired term includes concentration changes over time as well as tide effects. It does not identify the same water parcel.

## Reproduce the first test

The [registered question](bacon-return-exchange-plan.md), [input hashes](inputs.json) and [balance](balance.json) cover all 16 archived ports. Port names give node then channel. Positive points into the node except for the two ends of 106. Raw amounts are summed volumes in m³ and conductivity times those volumes. The totals prefixed with `all_` include the full duration. Relative quantities use only blocks with a measured reference and report the duration and count. Short last blocks stay in each sum. Missing values are never filled. For November 19 many blocks have only 25 out of 100 possible readings. A block mean from sparse readings can be biased.

Run `python exchange.py --check` and `python -m pytest -q test_exchange.py` from this directory. The three block lengths reuse the same four model histories. Only four starts contribute evidence, with three sensitivity checks each. These replays used observed forcing on the first three starts. No time-matched DSM2 forecast is available here.

**Decision.** Investigate the conductivity delivered from upstream before changing another local mixing coefficient. Do not change the operating model. All four controls still lose to holding the last Bacon Island reading. A comparison at Holland Cut can tell whether the model is already too salty there.

