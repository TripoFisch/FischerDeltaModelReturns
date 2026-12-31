# Hydraulic sensitivity to the timing of a fallback

The earlier [full-network test](../freeport_routing_20261231/reproduction.md) replaced the whole Sacramento source after issue. That choice harmed the first week. In this separate experiment the existing controls supply every prescribed input through at least day seven. The archived schedule beyond issue may contain later information. Keeping a week unchanged is a useful physical constraint here and is not proof of valid issue-time forecasts.

## Methods

The model receives one source setting every five minutes. The fallback target is the arithmetic mean of the 300 input settings ending at the launch clock. No later rate, forecast or measured observation enters this target. Each original historical setting remains unchanged until the chosen time. Thereafter a fraction of that setting is replaced with the target, starting with the next step and reaching one at the end of the ramp. The upstream node calculation and its corresponding transport record change together.

| Code | Wait after issue | Ramp length | Fixed from |
| --- | --- | --- | --- |
| week_half | 168 hours | 12 hours | 180 hours |
| week_day | 168 hours | 24 hours | 192 hours |
| ten_day | 240 hours | 24 hours | 264 hours |

The first week must reproduce each original station, quarter and position exactly. A separate native step check identifies the original schedule divergence. Only later scores can improve, so the strict gain requirement is applied to the second week. Full-period error, centered water level and direction misses may still reject an alternative. Use the same coverage tests, both earlier starts, four later starts, later omissions and original network controls. As previously, positions at Sutter and Steamboat are checked separately. Fixed sites appear under USBR to avoid duplicate rows. The DSM2 repeat uses the original inputs. It cannot establish a direct ranking against a modified supply.

## Reproduction

Use the same environment and archived inputs as [the source routing experiment](../freeport_routing_20261231/reproduction.md), including the corresponding study folders on the validation import path.

1. Run `source_taper.py ARCHIVE_BASE FORCING_RAW ROUTES NEW_TRIAL DAY:CODE` for each of the six accepted launches and three table codes. Use one new private folder for all 18 results. Every execution checks the six immutable original hydraulic receipts.
2. Run `grade_taper.py PRIVATE LAB216 PROJECTIONS FORCING_RAW ROUTES NEW_TRIAL OUTPUT`. Only if all runs pass the original water checks and source invariance tests can the scores be calculated. Retain original controls, failures and adverse results. Copy aggregate CSV and JSON files to this study only.
3. Run `verify_taper.py`. It tests synthetic ramp endpoints and masked future settings, repeated original measurements and the summary decision from the stored aggregate results.

## Why the unchanged first week failed the historical score test

The registered [follow-up on centering](centering.md) preserves the original failure. Raw first-week stages and discharges were identical in every run. The shared historical scorer in [fork_grade.py](../delta_shear_transfer_20261230/fork_grade.py) subtracts a single mean stage residual for each station and model over its entire launch. The weekly scores then retain any difference between that weekly offset and the complete launch offset. This permits week-two stages to alter week-one scores even though no week-one prediction changed. There is no backward movement of water.

The offset table gives the mean residual over the full launch and separately for each week. Squared RMS with the original centering must equal the squared RMS after subtracting that week's own mean, plus the square of the offset difference. Rebuild both conventions directly from matched stage readings, then check the identity on every row. The within.csv diagnostic uses the second convention for weekly results. The full-launch scores are the same by definition. Neither convention changes a water level, a flow prediction or an operational scorecard. Removing the mean within each week can also hide real changes in mean level. Use registered datums for absolute accuracy and label the convention when comparing tidal shape.

The earlier [source routing](../freeport_routing_20261231/reproduction.md) and [gate sensitivity](../cross_channel_risk_20261231/reproduction.md) studies used the complete launch offset in their weekly station tables. Their flow comparisons and full-launch level scores are unaffected. The [input audit](../freeport_forcing_20261231/reproduction.md) separately computes its own means in the individual periods of levels.csv.
