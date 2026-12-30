# Which new overpasses actually measure the transitions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-dates-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Thirteen usable earlier dates and thirteen later dates cover the three registered flow groups.

## Question

Can the finer sensor sample moderate, low and broad flow without selecting by visible water or reusing the old picture dates?

## Method

A catalogue check found two processing revisions for a single 2019 acquisition. Treat all same-day revisions as one observation. Require the same platform, orbit and tile. Use the latest processing timestamp. Keep identifiers and reasons for discarded versions. Restrict candidate acquisitions to less than 55 percent cloud across the full tile and no 31 May requests. Preserve 2017 to 2019 as development and 2020 to 2023 as transfer. Remove any date previously scored on Landsat from the primary later set.

Check public product and granule metadata first. Verify scale and any shared offset before comparing green to near infrared or shortwave infrared. Use the tile sensing time where possible, retain catalogue time for a clock check, interpolate the event-mode YBY stage and computed flow no more than 30 minutes in either direction, and exclude missing brackets. The satellite scores may not choose the clock or stage.

Select at most eight ordinary dates below 50, eight moderate dates from 50 to 500 and four broad dates above 500 cubic metres per second in each era. Where a group exceeds the cap, prefer less tile cloud with one date per calendar month first, then use remaining slots. Preserve all unsampled dates. Stop on access or quota responses. No date outside registered source windows.

## Measured

Report missing metadata, distinct dates and their eligibility, station completeness and measured ranges. Require at least two usable moderate and broad cases per era to claim a transition. Do not enlarge the scope after seeing transfer data.

## Results

Of 182 dates, 75 failed the cloud screen and eight overlapped earlier Landsat comparisons. Three of the 99 remaining dates lacked a complete station pair. Eight lacked verified reflectance offsets. The acquisition cap omitted another 57.

The 16 earlier attempts included eight ordinary, four moderate and four broad flows. The 15 later attempts included eight ordinary, five moderate and two broad flows.

After the visibility screen, seven ordinary, three moderate and three broad earlier dates remained. Later support covered eight ordinary, three moderate and two broad dates.

## Physics

Selecting cases on cloud metadata and station observations before looking at the imaged water limits selection by apparent model success.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Retain the original cohort and mark unsupported scenes explicitly. Do not compensate with additional dates.

## Limitations

Tile cloud metadata may be unrepresentative of this small area. Stage sampled at granule time is not an in situ optical flux measurement. Computed river flow is used only for stratification.

The tile cloud statistic describes much more than this floodway. It does not guarantee a clear channel. Only two later broad floods passed.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:59:27.440291+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-dates-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-dates-20261230.json)
