# Do other Delta thermometers support changing the surface heat calculation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-pondchannels-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Ten more mapped thermometers offer 18,031 temperature comparisons. They do not support a blanket change to heat exchange in the pools.

## Question

Would the same atmospheric storage-pool calculation improve water temperatures on a larger independent channel list?

## Method

The six earlier stations emphasize a few interior and western channels. The existing conductance register can locate additional temperature series with the same provider and station ID, without choosing channels by thermal skill. These instruments verify modeled channels rather than conditions inside a nearby lake.

## Measured

Matched CDEC temperatures at additional conductance stations using exactly aligned quarters and at least 168 pairs over seven UTC dates per station and launch.

## Results

Registered before comparing these estimates.

Of 29 additional CDEC channel registrations, ten have adequate temporal and geographic support in at least one launch. GLC, HUN, MSD, MSL and SRH qualify on five or more launches. All 14 captures reproduced the original six channel arrays exactly.

Across 40 qualifying station-start pairs, channel RMSE is 0.97931°C for unchanged water, 0.98508°C with pool exchange and 0.98318°C for holding. Only two launch means improved. The average error beyond day seven rose from 1.01275 to 1.02734°C.

Removing the geographic screen admits RRI with 9,342 more matched records. On these 27,373 comparisons the three errors are 1.08203, 1.08717 and 0.98894°C. RRI's recorded channel assignment has no mapped coordinate under this screen and is not a verified point match.

The strongest favorable response is at LIB where the channel error falls 0.352°C. FAL worsens 0.260°C, VCU 0.161°C and DSJ 0.143°C. All four have a single qualifying launch.

## Physics

The additional list checks the model at registered channels separately from the point forecast. Positions inherited from a conductance registry do not confirm identical temperature instrument placement or depth.

## Prediction

The full-area treatment loses to both holding and the original channels on the mapped group. In the larger sensitivity, holding beats both channel calculations.

## Decision

Reject the broad improvement claim. Retain the expanded verification group and test whether its pre-issue thermal information helps other reaches.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

All seven dates were already used for development. The station mix varies by date, and the illustrative single-date changes do not determine the decision.

## Reproduction

Run python -IB tools/validation/heat216_residence_20261230/audit_pondchannels.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:31:23.266766+00:00.
- 2026-12-30 · Reject the broad improvement claim. Retain the expanded verification group and test whether its pre-issue thermal information helps other reaches. Recorded at 2026-12-30T16:45:15.885998+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-pondchannels-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-pondchannels-20261230.json)
