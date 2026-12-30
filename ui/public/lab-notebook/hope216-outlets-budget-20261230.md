# How much water would have to leave New Hope between the previous pictures?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-budget-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The abrupt March change is much larger than the apparent reversal between the two April loss rates.

## Question

Can a small change in weather or observation timing explain the apparent jump from the earlier seven days to the following sixteen?

## Method

Use the previously mapped survey, alternating training halves, five 1986 stage-fit images and two earlier dry controls from the local prior investigation. Preserve the initial and later fitted stages and volumes independent of optical support changes. Recompute elapsed intervals using exact satellite acquisition times. For the three initial pairs rederive mapped volume changes and censoring limits. Keep any relationship inferred using the target separate from predictions.

Measure the sensitivity of net loss to independently perturbing either starting or ending level by plus or minus one, five and ten centimetres, without using these as actual instrument error. Also apply a common vertical datum shift to terrain and observations. Compare the first and later equivalent rates and check how large a relative correction is needed to eliminate an apparent increase. Preserve exact signed net storage change, without clipping an increase into zero loss.

Report wet area from the storage derivative, area averaged through a linear head path and volume conservation under dry and flat limiting surfaces. Keep the hydrologic area convention distinct from camera projection. Check duration splitting and integration with independent compensated volumes.

## Measured

Report the unavoidable apparent change under the discrete uncertainty scenarios, compare the two spatial halves separately and avoid normalizing volume by unknown pond area.

## Results

On opposite training halves the first interval loses 0.13 and 2.42 m³/s. The next two lose 8.85 then 8.64 and 8.50 then 8.72 m³/s.

Moving the common 6 April image level by +0.77 or −0.80 cm eliminates each apparent rate change. Either sign is possible with independent one-centimetre shifts. The earlier 21 March shift needed to eliminate the first jump is −15.76 or −10.98 cm.

Changing clear support at 21 March shifts estimated storage by about 447,000 or 316,000 m³. A common datum shift leaves rates unchanged. Independent volume sums differ by less than 0.00001 m³.

## Physics

The mapped footprint of 33.74 km² includes the connected margin. A small vertical change can move a large volume over extensive flat surfaces.

## Prediction

The study compares historical development records and explicit sensitivity cases. Issued forecasts and competitor models were outside this test.

## Decision

Preserve the signed balance and test the disputed April sign on identical clear pixels before considering any new time-dependent rule.

## Limitations

The original level estimates come from optical wetness and do not constitute direct gauge readings. A sharp change in atmospheric demand, inflow or drainage is not uniquely identified by a net loss change.

These are image-derived equivalent levels. The centimetre shifts are diagnostic thresholds without assigned probabilities.

## Reproduction

Use the New Hope terrain, public weather and historical event inputs and the separate Twitchell meter files documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_outlets_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:31:47.446566+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:58:28.530350+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-budget-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-outlets-budget-20261230.json)
