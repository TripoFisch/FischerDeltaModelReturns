# Does the apparent improvement come from one suspect gauge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-renewal-uncertainty-20261228.html) · Delta salinity · 2026-12-28 · completed

Two point estimates survived all 136 sensor tests each.

## Question

The early gain is concentrated at stations that report earlier readings. The initial signal can change under bias or missing data.

## Method

On unchanged reference water and tracer output, test each surviving outside-band renewal law. Omit the point correction at one source channel in turn. Separately perturb its initial measured level and standard deviation by plus or minus 3%, leaving the comparison readings fixed. Finally remove the last observation before computing its level and variance, enforcing the same coverage. Evaluate all supported time windows. Report no-correction and unsupported cases, hold wins and unchanged excluded-site predictions.

## Measured

Require no more than 5% added error anywhere, no lost hold wins in any horizon, no positive aggregate mean or median on whole or week two, no new negative values and no matched QUAL losses. The nominal method must still beat 96. Label as gauge estimates only, conditional on input records, not transport gains.

## Results

Raising the channel 58 input 3% exposed a 7.31% loss under the exponential mixing rule. The worst losses for displacement and surviving water stayed at 3.89% and 4.02%.

Neither surviving rule lost a hold win in any horizon or altered the excluded estimates. Tests covered 34 channels, changing the new observation estimate only.

## Physics

Following water until it leaves a channel reduces sensitivity to an old reading. Its true residence time remains uncertain.

## Prediction

Surviving water gave the larger nominal improvement of the two, at 0.330%. Most sites still do not beat holding.

## Decision

Retain both outside-band gauge estimates for local research only. Reject complete mixing for this use.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain both outside-band gauge estimates for local research only. Reject complete mixing for this use.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-renewal-uncertainty-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-renewal-uncertainty-20261228.json)
