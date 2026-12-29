# Does softening the shear correction near slack help on the original 31 development issues?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/current-transfer-return-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The slack transition improved velocity at the same 30 of 31 earlier issues. USGS false calls rose and flood misses increased, reversing the more favorable result at the new stations.

## Question

The new stations favored a smooth transition around zero current. Can that same transition improve detection and timing on the older campaigns?

## Method

Repeat the three continuous weights and shear cap unchanged on the already opened 27 USGS and four NOAA cases. Primary is the factor U²/(U²+S²) using the earlier RMS half-difference S. Check the previous seven-frequency, agreement and held benchmarks against their stored scores. Do not issue a forecast using target profile data.

## Measured

Use only up-looking, six-minute instruments with a recorded flood axis, at least six contiguous bins, good quality bin flags and monotonically decreasing depths. Remove the most surface-exposed bin. Require complete target clock bounds to one interval and 80% paired coverage in each fortnight. Retain every excluded station and reason, with no substitution. Report equal-issue velocity RMS error, day 14, 90-minute penalized flood and ebb timing, missed turns, opposing samples found and false calls at 2 cm/s. Check mean velocity to 1e−12 m/s. Require lower mean velocity and day 14 errors, no station loss above 5%, at least as many hits and no more false calls, no worse mean timing in either direction and no loss against a held profile on matched issues. Require gains on both coasts for general adoption. No setting may be chosen per site. Retain the two archives separately and report how many sites change sign. This is a test for failure, with no promotion based only on these data.

## Results

On USGS the speed rule reduced velocity error from 0.13654 to 0.13568 m/s, winning 26 of 27. The four NOAA issues improved from 0.14547 to 0.14387. Both rules beat the harmonic estimate on exactly the same station periods. The last-reading control lost all comparable cases.

USGS hits rose from 269 to 279, but false alarms rose from 633 to 643. Flood misses increased from 28 to 29 and ebb misses stayed at three. NOAA hits rose from 263 to 274 and false calls declined by two to 355.

Reversing the weight gave 272 USGS hits and 558 false calls with a smaller velocity gain at 24 of 27 issues. The cap retained the original 287 hits and 571 false alarms. The historical mean-error weight returned 275 hits and 639 false calls.

## Physics

A velocity-only weight changes how rapidly shear adjusts at slack. Its benefit for the most difficult signs is inconsistent across records.

## Prediction

The primary rule failed the false-alarm and timing requirements on the older cases.

## Decision

Keep the original agreement calculation for research. Do not introduce the speed gate operationally.

## Limitations

All older profiles and the ten newer records have now been inspected. The reserved stations and dates remain separate.

Add the same 27 eligible 2021–22 USGS site-months as the previous seven-frequency forecast study to the previously opened NOAA profiles with 28 days before the 2013-08-27 Bay and 2019-09-29 Hudson cutoffs and 14 days after. The three Bay sites share a date. All 31 target intervals have been inspected. Use the same full timestamp pairs, coverage, bins and orientation as the tide-prediction transfer test. Leave the USGS 2023 shelf closed. No true competitor has a matched two-layer record here. This diagnostic uses archival data and cannot prove when the readings were delivered.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/current-transfer-return-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/current-transfer-return-20261229.json)
