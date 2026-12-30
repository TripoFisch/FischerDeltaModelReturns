# A new set of years for the moderate-flow question

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-protocol-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The acquisition and training split was preserved. Cloud-free views did not guarantee that the verification winters would include floods.

## Question

Can a physically separate transition between first inundation and broad conveyance beat a constant flow cutoff on previously unused pictures?

## Method

The open channel development period for USGS 11453000 is calendar 2015 through 2023 as established in the earlier onset study. No later year, project holdout, Jones Tract or other station is in this protocol. The prior 2017, 2019 and 2023 Woodland results remain visible as development evidence.

Restrict new imagery and station windows to January through May 2015, 2016, 2018, 2020, 2021 and 2022. Use 2015, 2016 and 2018 for exploration and additional geometry controls only. Keep optical labels from 2020, 2021 and 2022 closed until the candidates and the verification code have been frozen. Only acquisition times, catalogue dimensions and source completeness may be inspected in those three seasons before locking. All fitting for these later images must end before calendar 2020. The already viewed 2023 sample can motivate tests but cannot train an estimate for these dates.

Use Landsat 8 and 9 on the same 66 by 100 footprint, same clear fraction of 65 percent, same QA water and independently evaluated reflectance rule. Only measured contemporary stage and flow, and where available preceding observations, may drive the prediction. This tests a mapping at known water level rather than an issued forecast. Exclude missing values from every paired arm. Register follow-up methods and separate discoveries before scoring.

Primary comparisons use equal support across the new dates. Require a physically motivated candidate to improve both optical rules relative to the unaltered bank calculation, the static map and the earlier 100 cubic metre per second diagnostic switch. Require gains to survive removing the best day and no greater error at high flows. Require at least eight clear dates including multiple winters and at least two moderate cases from 50 through 500 cubic metres per second for a transition claim. Retain calendar-year error and effective sample counts. No production change.

## Measured

Report support and verification status, including whether the available periods can actually test moderate and high flows. The field section archives have already been examined on prior questions. They remain development measurements, not fresh validation.

## Results

Of 28 additional earlier views, 14 met the clear fraction and 13 also had station support. Together with seven previous dates and 19 historical views, this gave 39 training dates in eight years.

The lock at 16:43:45 UTC on 30 December 2026 pinned the method and receipts before opening station or image observations from the 34 later catalogue opportunities.

Twenty-five later views met the support requirements. All were ordinary low flows.

## Physics

The same optical window permits a paired comparison. Water level at image time remains a measured input.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Retain the earlier versus later split. Do not use later ordinary scenes to claim moderate-flow transfer.

## Limitations

Weather, time of day, channel management and light conditions can change from year to year. A new image date in an open period does not constitute a new holdout benchmark. Links to the earlier studies identify the role of all existing data.

The 2023 images were already familiar and never entered the fit. The remaining years are open historical development data.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:27:23.485859+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-protocol-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-protocol-20261230.json)
