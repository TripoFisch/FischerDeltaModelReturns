# Could a few dates or a few campaigns explain the gain from transverse velocity?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-confidence-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Using the interaction of the two tidal bands reduced 14-day speed error in 57 of 66 historical comparisons. The independent number of field campaigns is much smaller.

## Question

How large is the typical change and how often do whole groups of tides give the opposite conclusion?

## Method

For the uncorrected interaction against joint fit, report the paired difference by deployment, site and launch date and paired wins. Use 10,000 block bootstrap draws at the issue month for USGS and at the campaign level for NOAA. Also show the percentage removal of the remaining gap to the instrument under the same RMS metric, with holding compared only where valid. Count sensitivity when deleting observed events contained in only one reading. Recompute probability-independent speed margin rankings at the same full allowance when declaring only sustained events correct.

## Measured

Report the 2.5 and 97.5 percentiles. Require gain across every omission and no positive endpoint to support a directionally clear improvement, separately by group. A single cluster cannot support an interval. Require at least the original joint method’s sustained hits at the same count for all groups. Do not treat resampled observations or clusters as new deployments or as calibration uncertainty.

## Results

The interaction beat a constant last reading in all 65 comparisons with an available final profile. On the inland records it improved 22 of 27 and cut error by 3.56% versus the joint tide. Resampling 13 launch months gave a 95% interval for the reduction of 0.138 to 0.592 cm/s.

In the earlier NOAA Bay and non-Bay groups error fell 2.87% and 2.41%. The reduction intervals were 0.236 to 0.318 cm/s across two Bay campaigns and 0.110 to 0.334 cm/s across six elsewhere. The later Bay gain of 1.09% comes from a single campaign. Three later campaigns outside the Bay gave 1.37% with a range of 0.019 to 0.305 cm/s.

Requiring two adjacent readings of opposition, the equal-count ranking changed correct calls from 240 to 245 inland, 386 to 410 and 731 to 739 in the two earlier groups, and 44 to 48 and 20 to 18 in the later groups. Dropping isolated readings therefore leaves one group worse.

## Physics

The interaction captures a repeatable part of two-dimensional tidal motion. Opposing currents are a more demanding test because they require simultaneous agreement at two depths.

## Prediction

The clustered comparisons support a speed improvement on these development records. One campaign gives no independent interval. Neither repeated readings nor resampling resolve instrument calibration or missing delivery times.

## Decision

Prioritize an independent velocity forecast check. Keep the warning rule experimental and leave live settings unchanged.

## Limitations

Development replay only. Restrict USGS archive DOI 10.5066/P14QSDXY to the 27 already scored station starts in fortnight.py, including its masks, omitted windows and 2021–22 time limits. No new USGS test or 2023 profiles. Three sites have 15-minute profiles, two sampled half-depth means and an inland-positive axis. Keep the USGS cross-channel sign as archived. All estimates launched on the original dates use only the 28 preceding days and astronomical clocks. We lack original arrival times, datum revisions and a matched DSM2 forecast of layered speed. Point velocity cannot establish channel discharge or salt flux. No production change. All 39 historical NOAA deployments are already open from the paired survey and predecessor studies. Use their exact archived input records. The 28-day history is the only input beyond the clock. Require the earlier coverage rules. Never open another held record here. No paired DSM2 velocity at the same depths. No production change.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-confidence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-confidence-20261229.json)
