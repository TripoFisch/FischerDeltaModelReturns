# Can we retime a predicted reversal without replacing it?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-anchor-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Moving the original forecast times closer to slack reduced timing error on some matched events. It lost seven to ten matches across the full record.

## Question

Selecting the strongest predicted margin over a fortnight lost distinct episodes. Can a local correction improve the estimated time while retaining every episode the original tide predicted?

## Method

Use the joint episode sign and midpoint as the anchor. Search the interaction forecast at every minute within 30 minutes, clipped to the forecast horizon and to half the distance to either neighboring anchor. Choose the maximum same-sign margin, breaking ties by smallest shift and then earlier time. Compare two alternatives using the closest approach to zero mean flow and the midpoint between anchor and maximum margin. Never inspect observations to place or remove an alert. Retain the reference counts and signs.

## Measured

At 2 cm/s and 30 minutes, require at least the original joint hits, no greater missed-event penalty and no greater absolute error on matches per group and per campaign omission. Report changes at 15 and 60 minutes and cutoffs 1 and 4 cm/s. Repeat the unshifted episode counts and penalties against the first episode study exactly.

## Results

The original 711 site, threshold and timing-window comparisons reproduced exactly. At 2 cm/s and a 30-minute allowance the joint tide matched 633 of 1,337 measured episodes. Moving the time to maximum same-sign margin matched 623, moving it to minimum absolute column speed also matched 623 and the halfway correction matched 626. All retained 877 calls.

Inland the two full shifts each lost seven of the 92 earlier matches. Their mean absolute time differences on matched events fell by 1.61 and 1.58 minutes, but the penalties including misses rose by 0.65 and 0.66 minutes per observed episode. At the eight additional Bay sites both kept all 42 matches in aggregate and increased mean timing error by about half a minute.

At a 15-minute allowance the two full shifts lost seven matches and the half shift lost 14. At 60 minutes all three lost one. No combined threshold and timing window improved the total count. At 4 cm/s and 60 minutes all three tied the original.

## Physics

A time of minimum mean flow is often close to maximum opposition. Its exact timing can still be on the wrong side of the permitted window.

## Prediction

Better errors on the events that remain matched can be a consequence of losing harder cases. Charging for missed episodes changes the decision.

## Decision

Keep the original midpoint timing for the reference. Reject all three automatic shifts and retain the full match and penalty counts.

## Limitations

Separate follow-up using only the 27 opened USGS starts, the earlier 30 and later nine NOAA coastal starts from modal-return, and the 14 opened sweep-trial stations. Keep the five earlier groups and the two additional groups separate. The original observations, masks, orientation, fitted interaction tide, history and issue cutoffs do not change. Recompute and check scores against the published or sealed controls. No newly held-out instruments or dates here. Exclude all reserved USGS and laboratory cases. Keep the limitations on delivery time and sensor accuracy. Historical fits of velocity at two depths do not establish a change in discharge, salt transport or the operational model. Phase and event tests are follow-ups after the point rankings. Keep the same eligible launch list. Score six-minute instruments and fifteen-minute instruments separately and retain the seven survey groups. These are development comparisons. This timing question follows the distinct-episode result.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-anchor-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sweep-trial-anchor-20261229.json)
