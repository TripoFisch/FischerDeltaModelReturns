# How often can an island wake put two layers in opposition without a salt gradient?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/current-transfer-wake-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The physical flume showed opposing layer motion around an island. Simulating it with neutral drag and zero horizontal salt gradient missed those currents.

## Question

A reversal indicator can mistake an island wake for an effect of density. Can real laboratory velocities expose this ambiguity?

## Method

Use Paul Branson’s oscillatory shallow island wake experiment, UWA 2025, DOI 10.26182/wzfp-n564, Run24 only. Verify the archive and units. Identify the main motion from coordinates and metadata. Split the measured water column into lower and upper halves. Require at least two valid height samples per half. Compare local opposite flow against a neutral two-layer drag model driven by the measured column mean with zero salinity contrast. Confirm the stabilizing rule collapses to neutral. If physical dimensions or time are unavailable, report only the diagnostic. Separate near versus far field using recorded island position where identified. Otherwise use fixed thirds of the observed streamwise extent without claiming cause. Do not report tide timing without a resolved time axis.

## Measured

Show both signs, missing observations, sensitivity to a threshold of 2%, 5% and 10% of representative speed, and comparison after averaging over horizontal positions. When possible, use the first half to identify scales, the last half for the diagnostic. Check exact neutral identity and zero added mean. Do not infer a salt flux from velocity alone.

## Results

In Branson’s oscillatory flume 2,977 of 2,997 fluid columns had complete profiles. At a threshold of 5% of reference speed the near zone had 5,363 opposed samples out of 157,208. The far zone had 7,824 out of 354,836. Both flow directions were included.

Near the island the count varied from 9,178 at 2% to 2,296 at 10%. Farther away it went from 15,898 to 1,161. After spatial averaging, only four of 172 near frames and two far frames had opposing halves at 5%.

The neutral drag approximation made no positive calls at 5%. Its solution with the stabilizing switch was identical when density forcing was zero.

## Physics

The observed layer motion challenges the neutral approximation. Velocity measurements alone cannot identify the separate effects of bottom friction, a wake or density.

## Prediction

This is a measured-mean reconstruction and a check on the indicator. It does not measure forecast accuracy.

## Decision

Use this wake as an independent control when evaluating density-driven reversals.

## Limitations

The laboratory threshold is about 0.26 mm/s at 5%. Correlated pixels are not independent events. No density profile was supplied, and the test assumes a neutral fluid.

Use only the published laboratory run. Leave Run09 sealed. Keep raw files outside the notebook. Archive access failures or missing dimensions must stay visible. This is an independent physical analogy with no estuary model competitor, and no basis for tuning a field coefficient.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/current-transfer-wake-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/current-transfer-wake-20261229.json)
