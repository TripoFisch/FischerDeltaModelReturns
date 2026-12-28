# Later salinity observations preserve the repeat baseline advantage

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salinity-followup-20261206.html) · Delta salinity · 2026-12-06 · completed

Actual T12 and T13 arrivals expand supplemental support to 284 pairs. All 223 T11 pairs remain unchanged; the 24-hour repeat baseline still leads. Original stored baselines remain a separate 36-pair ANH cohort.

## Question

Do later observations change the conclusions on fixed earlier support, and where do new errors and missing windows occur?

## Method

Freeze T12/T13 selection and source/input hashes before inspecting their scores; disclose already known T12 operational counts. Reuse actual installed captures without requesting observations or restarting the timer.

Independently reconstruct raw QA, unchanged predictions and both named baseline captures, preserving the exact common support within each cohort.

Compare T12 with T11, T13 with fixed T11, and T13 with T12; retain every station/region/lead harm, delayed/newly elapsed partition, revision, loss and unavailable window.

## Measured

Forecast origin remains December 6, 03:00 UTC; actual capture cutoffs are 12:00 and 13:00, with provider receipts at 12:05 and 13:05. Latest accepted target times span 03:15–12:45 UTC.

T12 has 256 supplemental and 32 original ANH pairs; T13 has 284 supplemental and 36 original ANH pairs. T13 includes 112 western and 172 interior supplemental pairs.

All 223 supplemental and 27 original T11 pairs remain present with unchanged accepted values. T13 adds 61 supplemental pairs: 21 delayed and 40 newly elapsed, with no newly represented station, loss or accepted-value revision.

At T13, 36 of 320 elapsed station/time opportunities lack accepted observations. PPT still ends at 08:00 UTC. There are 1,228 unelapsed future target times, no qualifying daily means and no storm classification.

## Results

T13 supplemental MAE in µS/cm: free 570.36, once initialized 613.09, native cadence 597.03, persistence 841.83, 24-hour repeat 250.40 and 25-hour mean 725.95.

Initialization and native cadence have aggregate MAE harms of +42.73 and +26.67 µS/cm relative to free. Repeat beats all physical branches on aggregate, western and interior support; all three simple baselines beat all three physical branches on the interior panel.

Original ANH remains separate: repeat 172.31 µS/cm, free/native 1128.24, initialized 1261.10, persistence 862.11 and 25-hour mean 603.58. There is no original-cohort western comparison.

All fixed T11 scores are unchanged. Aggregate changes come entirely from additional observation support, not forecast improvement. T13 retains every 126 original and 363 supplemental overlapping harm row.

The bounded compute and offline replay pass 147,025 scalar checks, including 11,880 additional partition/site/region/lead panels. A first portable reader filename mismatch is retained; its separately versioned correction changes no numerical result.

## Physics

Physical arrays, station operators, initial states and pre-origin boundary provenance remain frozen. This audit changes no transport physics.

## Prediction

The day-one prefix favors the 24-hour repeat baseline; initialization and native cadence remain worse than free on supplemental aggregate support.

## Decision

Keep both baseline cohorts and every harm public. Do not promote a branch or extend this frozen forecast.

## Limitations

This is a retrospective arrival audit of previously issued prospective forecasts, not a newly issued prediction. The correlated day-one observations do not establish 14-day skill or significance.

The original and supplemental baseline captures have different support and remain separate. Missing observations, empty later leads and unknown storm classification are retained.

The frozen forecast remains 317 hours, ending December 19 at 08:00 UTC, 19 hours short of 336 hours. Future operational coverage work is tracked in issue 267.

## Reproduction

Run python tools/validation/salinity_followup_20261206/reproduce_portable.py --out a-new-directory from the repository root; it reads only hash-verified local evidence.

For a checkout-free replay, download the new archive, its receipt, download_portable.py and the linked prior T11 archive, then follow README. The old prediction arrays are referenced by exact archive/member hashes rather than duplicated.

Run python -m pytest --import-mode=importlib tools/validation/salinity_followup_20261206/test_followup.py -q -p no:cacheprovider for support, QA and tamper regressions.

## Record history

- 2026-12-06 · Completed the separately authorized T12/T13 arrival audit. Preserved earlier T06–T11 publication and all forecast bytes; retained the portable-reader failure and versioned correction.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salinity-followup-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salinity-followup-20261206.json)
