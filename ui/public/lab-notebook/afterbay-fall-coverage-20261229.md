# Can the reservoir heat model be applied after midsummer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-fall-coverage-20261229.html) · Feather reservoir seasonal transfer · 2026-12-29 · completed

The later-season extension has 319 eligible initial reservoir states across 333 starts.

## Question

Do the low branch, intake proxy, Afterbay volume, water temperature and release measurements exist on later launches?

## Method

Retrieve only the extra public CDEC data needed for July 23 through November 20 in 2023, 2024 and 2026. Preserve URL receipts, hashes, units and raw timing. Compare the overlapping start of this history with earlier branch data and check coverage, closure, duplicates, flags and clock alternatives. Record missing inputs before scoring.

## Measured

Bound each request, pause between calls, stop on rate limits or denied access and preserve partial coverage. No later reading may be substituted for a missing earlier one.

## Results

The 30 new public CDEC responses contain 17,440,813 bytes. All 7,866 overlapping time and sensor pairs agree with the earlier archive, including quality flags.

Of 111 starts per year, 105, 110 and 104 passed the source screens. In the transfer calculations the correction retained the same missing dates as the original thermal pulse.

## Physics

A branch correction requires a trustworthy split and a known release temperature proxy. Unavailable information cannot be supplied by later discharge measurements.

## Prediction

The records preserve measurement time. Actual receipt timing for the water data remains uncertain.

## Decision

Retain the verified records and the earlier forecast wherever the branch inputs do not qualify.

## Limitations

Research-only extension from 39 spring and midsummer launches to the distinct August 1 through November 19 daily starts in 2023, 2024 and 2026. None of the earlier two-pool target dates overlap the new targets. Autumn water temperatures have been studied with other forecasters. Only the new branch measurements are fresh inputs. Use pre-existing weather and station archives, new bounded CDEC release data, no USGS or 2025 data. No forecast, public model or warning change.

These dates were studied on other thermal methods. Air forcing was issued historically. Exact availability at launch of all original field observations and subsequent revisions is unresolved. No operational or biological conclusion.

## Reproduction

Use python -B verify_final.py public and the exact archived inputs and data layout in reproduce.md for numerical reproduction.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-fall-coverage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-fall-coverage-20261229.json)
