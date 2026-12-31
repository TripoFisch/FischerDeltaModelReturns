# One known astronomical neighbor can change the last level

The present [Delta boundary](../../../python/fdmr_runner/delta.py)
requests an astronomical range ending one step after its array. The
[store](../../../python/fdmr_store/__init__.py) excludes the upper
bound, so that range contains at most one extra quarter-hour tick.
The array omits it. A negative tide shift then asks for a value just
beyond the end. When it receives none, the
[extension](../../../python/fdmr_runner/forecast.py) holds the previous
level. No extra measured observation is needed to retain a known
astronomical tick.

**Keep the general rule under review.** Across 55 supported final
instants, using that neighbor reduced pooled final RMS from 9.085 to
8.915 cm. However, only 6 of 17 changed endpoints improved. Mean
absolute final error rose from 6.926 to 6.975 cm. Larger individual
misses have more weight in RMS. The improvement was concentrated in
2022–23 and reversed in 2024 and 2026.

| Year | Full 14-day windows | Changed endpoints won / changed | Pooled last-step error cm |
|---|---:|---:|---:|
| 2022 | 12 | 1 / 1 | 9.547 → 8.561 |
| 2023 | 12 | 1 / 4 | 9.948 → 9.009 |
| 2024 | 12 | 1 / 4 | 10.484 → 10.737 |
| 2026 | 21 | 3 / 8 | 7.178 → 7.771 |

The annual whole-forecast RMS changes were under 0.001 cm. The guarded
one-tick input matched the longer eight-tick diagnostic because the
affected historical shifts required only one extra tick. The first
branch kept exactly the same number of source calls. All unaffected
values matched exactly. Fourteen synthetic cases and 70 fallback
checks covered invalid, duplicated, absent and out-of-range samples.

The full-window summary includes only supported cases. The shortened
19 November 2026 challenge is shown separately. The monitoring export
ended near its capture time. Its missing 14-day endpoint cannot tell
us what future astronomy a live issue could actually obtain. Later
downloaded astronomy in the historical screen demonstrates the effect
of supplying the tick. Its original delivery remains unproven.

## Reproduction

Use the [earlier clock study](../delta_tide_clock_20261231/README.md)
and [2022 coastal study](../delta_tide_endpoint_20261231/README.md)
environment and source receipts. The read-only station adapter returns
only values in the actual half-open request range. It rejects a query
for measured water beyond the cutoff. The original boundary function
and reproduced unpadded control must agree exactly.

Run `python clock_tail_eval.py BASE FOLDER OLD STORE SNAPSHOT` once.
BASE contains the private 2023 files and the 2022 coastal subdirectory.
FOLDER contains the earlier 2026 atmospheric and level records. OLD
contains 2024 band records. STORE holds the historical gauge archive.
SNAPSHOT refers to a read-only monitoring copy. Keep the [case-by-case
results and support](tail.json) separate from the padded controls of
the earlier studies.
