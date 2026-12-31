# A separate test of unseen water

The registered question and hard dates are in plan.md. This study stays open until a verified lock and independent observations exist. A rehearsal does not count. Use an unchanged source checkout and read-only archives. Set PYTHONPATH to the repository Python directory and installed runtime. Use a separate, private folder outside the checkout for each command. Do not publish numerical forecasts, full receipts from the operational service, gauge histories or credentials.

First test the gates against a private copy of the original December archives using the study dependencies documented in feather_arrival_20261231.

```sh
study=tools/validation/feather_forward_20261231
python "$study/test_freeze.py"
python "$study/rehearsal.py" "$store" "$private/rehearsal-one"
python "$study/rehearsal.py" "$store" "$private/rehearsal-two"
```

The rehearsal uses the 30 December 2026 01:15 UTC start and checks that a second write is refused. The recorded digests identify the exact rehearsal code and data-free forecast fingerprint.

The original input capture separately seals the latest eligible FeatherYuba archive, its original mtime, and four preceding days of Thermalito Afterbay release records at 06:13 UTC. The independent publication receipt fixes the ledger and actual publication time. Abandon the live test on missing support, late capture, changed source, ambiguous inputs or mismatched clocks. The private research job may run only once on the first eligible publication.

```sh
python "$study/freeze.py" "$issuance" "$preissue" "$private/locked-0620"
```

Keep the forecast body and receipt in that private, immutable folder. First publish or retain its SHA-256 separately, then obtain a new observation snapshot at the end of a completed 12-hour interval. Use the Unix second of that snapshot as the cutoff and a fresh output filename. The verifier rejects dry runs, changed hashes, future cutoffs and immature first intervals.

```sh
python "$study/verify_forward.py" "$private/locked-0620" "$forecast_digest" \
    "$snapshot/fdmr.sqlite" "$through" "$private/results-$through.csv"
```

Use only rows marked usable. All nominal predictions use quarter hours. Published is limited to actual common points. Source uses hourly CNRFC guidance linearly sampled at quarter hours within its native duration, including whole hours. It is an input comparator as well as a forecast. Do not present this as a separate operational victory or extend guidance to 14 days. There is no agency score at Boyd’s Landing. Distinguish the two Gridley cells. Change and join leave the outlet gauge out. Offset, storage and travelling use the past outlet reading.

Read planned, common_after_lock, verified and the first and last matching times together. The private forecast begins later than the nominal run and ends on the original clock. The verification period never includes a target before lock or publication. Do not convert the missing front or tail into a complete 336-hour record. Retain each observation snapshot with its cutoff to track revisions.
