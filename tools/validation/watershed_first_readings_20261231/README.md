# First check of the protected issues

The 07:30 UTC check on December 31, 2026 established which instruments had reported in time. None of these early samples qualifies the corresponding full forecast. This is an observation coverage check, with all original models and holdouts unchanged.

| Study | Available on the registered clock | Limit |
|---|---|---|
| [Independent Delta sites](../delta_cross_site_20261231/README.md) | 64 matched conductivity readings at 15 of the 18 separately acquired sites | None has a complete window. The detached gauge archive adds no post-cutoff CDEC readings. |
| [Pump stations](../canal_pump_views_20261231/README.md) | Banks HBP returned one conductivity and one temperature reading. BKS, CPP and TRP had none. | A single reading cannot represent a sustained change. |
| [Banks inlet](../canal_banks_holdout_20261231/README.md) | The same HBP conductivity reading is available. | The supplement reuses the pump ledger. Counting it again would duplicate an observation. |
| [Two wind buoys](../bay_wind_holdout_20261231/README.md) | Five subhourly wind records apiece at 46013 and 46026, through 06:50 UTC | No exact 07:00 pair. Both sites were still in the original 45-hour forcing segment. |
| [San Pablo surface current](../san_pablo_native_closure_20261231/README.md) | No matched hours | The downloaded radar ends at 04:00 UTC. One planned target is too close to issue. Nineteen lack a matching observation in this file. |

## Why the timestamps matter

The detached station snapshot was taken at 07:15 UTC and contains 491,095 rows. CDEC conductivity in that snapshot ends at **06:00 UTC**, the cutoff itself. [The separate clock check](ages.json) confirms zero later readings. The [radar](checkpoint.json) retrieval completed at 06:30:15 UTC, with its latest observation still at 04:00. Receipt time does not substitute for observation time.

The independent station capture began at 07:30:11, the buoy capture at 07:30:12 and the pump collection at 07:30:13 UTC. The earlier seals and snapshot digests were checked before collection. The wind, station and pump checks only append new private observations. They do not alter the initial forecasts. The next scheduled observation set remains separate.

## Reproduce

Use the exact archived observations and resulting ledgers from the prior studies. No new web request is needed. From this folder run the following commands with ROOT pointing to the retained study directory. Each output must be a fresh file.

```sh
python checkpoint.py ROOT 20261231T073011Z 20261231T073013Z 20261231T073012Z checkpoint-copy.json
python ages.py ROOT checkpoint-copy.json ages-copy.json
```

Compare [the coverage receipt](checkpoint.json) and [the independent gauge check](ages.json). Keep all station measurements, individual forecast values and original receipts in the private archive.
