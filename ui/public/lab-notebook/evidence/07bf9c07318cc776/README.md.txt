# Frozen salinity T12/T13 followup

Completed bounded arrival audit, December 6, 2026. Actual installed captures T12 and T13 are compared with fixed T11 and with the preceding capture. No capture was invoked, no provider request made, and no prediction reissued. Earlier T06–T11 evidence stays unchanged.

[RESULTS.md](RESULTS.md) contains the latest scores, both baseline cohorts, fixed versus added support, every station, harms and missing windows. [protocol.json](protocol.json) fixes the cohort and prior exposure; [freeze.json](freeze.json) records the exact executed inputs and source. [evidence/results/execution.json](evidence/results/execution.json) records 147,025 passing scalar checks, including 11,880 partition/site/region/lead panels. The compute job used one CPU, 3 GiB memory, no swap and one numerical thread.

## Reproduce from a checkout

Install NumPy and pytest in the Python environment. From the repository root, with a fresh output directory:

```sh
python tools/validation/salinity_followup_20261206/reproduce_portable.py --out /tmp/salinity-followup-check
python -m pytest --import-mode=importlib tools/validation/salinity_followup_20261206/test_followup.py -q -p no:cacheprovider
```

The replay reads the exact existing T11 archive at its repository path and extracts only 15 hash-pinned prerequisite members. It does not execute the model or access the network. All six predictors use the same common mask within each named cohort. `sources/` preserves the previously published methods and v2 scalar auditor byte for byte. New partition auditing independently reconstructs support and all scalar metrics, including empty panels and missing windows. Test cases reject missing or duplicated partitions, altered metrics/harms, future observations, changed members and an incorrect prior archive; tiny positive harm rows remain.

## Reproduce using only public downloads

Download these four linked files into one empty directory:

1. `salinity-followup-T12-T13.tar.gz` — new source, raw captures and results only.
2. `receipt.json` — expected new archive and member-manifest identity.
3. `download_portable.py` — public download verifier; a notebook download may have a `.txt` suffix, which Python accepts.
4. `reproduction-T11.tar.gz` — the already published prerequisite archive. SHA-256: `4ba63bb74b7b8aede9eb667669c26a82e8ac6a17019f407ab4053f73af3212ef`.

```sh
python download_portable.py --archive salinity-followup-T12-T13.tar.gz --receipt receipt.json --prior-archive reproduction-T11.tar.gz --out reconstructed
```

Use the downloaded verifier's actual filename if it ends in `.txt`. Only Python and NumPy are needed for this replay. It checks both complete archive identities, exact selected member hashes, raw QA, fixed predictions/baselines, every score/support/harm audit and unchanged replay inputs. No checkout fallback or network is used. The new archive does not duplicate the old forecast arrays. Exact prerequisite source/destination mappings are in [prerequisites.json](prerequisites.json).

## Retained reader correction

The executed artifact is named `all-partition-lead-partition_panels.json.gz`. The first local reader expected `all-partition-lead-panels.json.gz` and failed before its partition audit. Its source and diagnostic repeat remain under `reproduce.py` and `evidence/replay-v1-failure/`; no execution artifact was renamed. Use `reproduce_portable.py`, `build_portable_download.py` and `download_portable.py`. The separate [portable-reader-manifest.json](portable-reader-manifest.json) pins these readers and the original failure. This correction changes only the expected filename, not scores, methods or the executed freeze.

`report.py` renders the descriptive report/figure from saved, already audited scores; it additionally needs Matplotlib. Its post-audit source is retained and hashed in the render receipt. Every public file is below 8 MB. The final artifact manifest and portable archive retain exact bytes independently of Git text normalization.

This is a day-one prefix with correlated observations. At T13 there are 284 supplemental pairs, 36 original ANH pairs, 36 elapsed station/time opportunities without an accepted observation, and 1,228 future target times. No 14-day skill, storm-specific conclusion or automatic promotion is claimed. The original 317-hour horizon and 19-hour shortfall remain unchanged.
