# Forecast age, data age and the repeated tail

## Scope

These checks describe the **pre-change adapter** identified by the four source hashes in summary.json. A test of the pre-change behavior is not a requirement for a later adapter to keep that behavior. Leave the original receipts unchanged. No new gauge observations or forecast values were requested. Only the six permitted historical windows and the Freeport clock metadata were examined. See [the original supply analysis](../freeport_forcing_20261231/reproduction.md) for the frozen section and forcing controls.

* An issue tag is the valid time of a forecast run, not a record of when the study could use it. The fetched-at clock marks when this local version was written. It can be later than the data provider's actual release. A local update may also overwrite an earlier version.
* For a strict replay, require both issue and receipt by the decision cutoff, a coherent issue throughout and matching inner and outer labels. Archive the first receipt separately from any copy timestamp. A model valid at midnight could be issued later. A genuine forecast record needs the intended publication deadline as well as the reference time. Count neither hypothetical backdated availability nor innocent collection lag as proof of a historical publication.
* Observation, retrieval and verification time are different. A later correction to an earlier observed value must not retroactively enter a previously sealed forecast. A missing timely copy in an overwritten store cannot show what that original value was.

## Historical checks

Use the same private archive and Python path as [the Freeport input check](../freeport_forcing_20261231/reproduction.md). Use the pre-change revision whose file digests are recorded in summary.json.

1. Run `python free_origin.py ARCHIVE_BASE PACKAGE FORCING_RAW OUTPUT`. This checks the package and database hash, uses a read-only SQLite connection and selects only timestamp, issue and retrieval metadata for FPOC1 discharge. It verifies that there is no archived Lower Sacramento issue folder in either package representation. It reads only the already authorized source setting arrays from FORCING_RAW for the tail check. No old station or prospective forecast series are re-scored.
2. Run `python free_origin.py` to check the frozen reports independently. To compare current code against the same synthetic fixtures, run `python free_origin.py --synthetic`. This last operation needs the study import path. It uses an in-memory store and disposable artificial files. It does not alter any real archive. On later code a rejected malformed archive or missing timely record can be the correct outcome.

The synthetic matched controls use a file labeled six hours before the decision and a timely receipt. Other cases vary the issue label, simulated time of receipt or inner member name. The older live-series reader checks a forecast label but cannot recover the version discarded by a later database update. The ZIP test sets a known file time on the synthetic fixture only. A production filesystem timestamp without an independent capture receipt is not adequate proof.

The discharge extension uses a synthetic, continuously rising ten-day input, one missing hour, subsequent recovery and a final hold to 332 hours. The configured 100-quarter moving average reaches a constant level 50 samples after the last changing setting. The first and last identical samples are included in a sample-count duration. Elapsed time between them is 15 minutes shorter. A weighted transport step can still include the preceding rate when the instantaneous input first becomes constant. Compare the same clock convention before interpreting the two durations. Matching a possible duration does not identify a river issue, storm forecast, fallback command or physical cause.
