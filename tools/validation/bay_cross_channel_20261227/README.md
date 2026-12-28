# A low flow at the Delta Cross Channel

Three studies registered on December 27, 2026 UTC. During the November rise in Sacramento River flow our gate input said closed. The gauge then measured substantial flow. A check that remembers the previous strong flow missed fewer of these episodes. It also carried water through too many quiet periods.

## The record

On November 19 the gate input switched from 2 to 0 at 10 UTC and remained at 0 from the noon issue through December 3 at 08 UTC. The input is `dcc_op` at RSAC128 on channel 365 next to node 342. At issue the measured discharge was −2.69 m³/s. From 3.25 to 8.5 hours later, 21 readings reached 30 m³/s in magnitude. There were 98.5 hours between the last of those and the next reading. Across 325 overlapping eight-hour windows, 2 were strong, 219 quiet and 104 unknown. The actual closure time is unresolved.

| Discharge comparison | Pairs | RMS error in m³/s | Mean signed error in m³/s | Wrong direction |
| --- | ---: | ---: | ---: | ---: |
| Archived DSM2 | 934 | 36.64 | −6.09 | 410 |
| Last reading | 934 | 36.85 | −8.79 | 616 |
| DSM2 during strong flow | 21 | 243.22 | −225.94 | 18 |
| Last reading during strong flow | 21 | 243.64 | −226.87 | 21 |

Zero counts as nonnegative. Small flows can change direction easily. The [prior paired study](../bay_martinez_head_20261227/README.md) used the same record.

## Could we tell from readings available by measurement time?

The local CDEC file has 4,716 discharge measurements and 1,579 level measurements between April 1 at 07 UTC and December 3 at 08 UTC. The hourly test starts two days into this window. Of 5,850 possible starts, 3,125 had suitable prior data. Only 3,011 also had clear eight-hour evidence afterwards. They overlap. The target is at least two strong readings, versus none. Independent records of physical gate movement were unavailable.

| Indication from past flow | Missed strong periods | False openings | Total errors |
| --- | ---: | ---: | ---: |
| Truncate the current rule at issue | 626 | 6 | 632 |
| Retain recent activity through slack | 34 | 45 | 79 |

July through September contributed only active periods. October errors fell from 101 to 47 but false openings rose from 4 to 29. November errors fell from 58 to 32 while false openings rose from 2 to 16. No start could be verified from stored receipt timestamps. The historical observation at issue was fetched days later in this copy.

## How long could an inferred opening last?

For 128 daily starts only six had evidence for every day through day 14. All six had activity throughout. We also retained the 1,378 individually supported start and lead pairs. The table gives the number of days misclassified by each rule when held unchanged.

| Lead day | Starts | Current | Extended |
| --- | ---: | ---: | ---: |
| 1 | 109 | 8 | 4 |
| 7 | 96 | 10 | 6 |
| 10 | 96 | 17 | 18 |
| 14 | 95 | 12 | 13 |

Keep the current settings. A missing operations record and a tidal pause are separate problems. Test the effect of a brief opening on the rest of the river before considering any change.

## Reproduction

Use the project Python environment on local Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` with the preceding watershed studies. Run `PYTHONPATH=python python -B tools/validation/bay_cross_channel_20261227/verify.py`. The three synthetic tests in `test_gate_clock.py` cover limited history, gaps and timing. Both machines reproduced the results. The guest check with 118 tests took five seconds and peaked at 101,179,392 bytes.

Regeneration needs `extract.py SNAP` in a fresh bounded research directory with the original nov19-frozen archive. The initial attempt assumed that the gate file lived inside the run directory. It stopped before any score. The verified location is the separate materialized path in the manifest. The 53 files matched before and after extraction, which took five seconds and peaked at 33,099,776 bytes. The archive receipt and checksums accompany the extraction.
