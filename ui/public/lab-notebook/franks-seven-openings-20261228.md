# Does a single salt concentration hide distinct sources in Franks Tract?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/franks-seven-openings-20261228.html) · Delta salinity · 2026-12-28 · completed

The model mixes seven openings instantly. Its western inflow was substantially saltier on all four starts.

## Question

Which of the seven connections carry different water, and where are they relative to False River and the Old River corridor?

## Method

Locate the seven archived junctions against the region's OpenStreetMap pool samples and the DWR March 2025 10 m elevation grid. Use the median projected easting of the pool points as a fixed west/east split. Compare area and positive depth volume shares at 0 and +1 m NAVD88. Use archive f6688061 and DEM 6cdda568 per bay_channel_shapes_20261228. On the existing one-pool control record signed volumes and incoming and outgoing tracer at every opening on every transport substep. Also check lateral terms, pool inventory, and the historical station inventory for independent local observations.

## Measured

Require exact station and water replication and agreement with the earlier 102 ledger within 1e-8 relative or 1e-5 absolute. Check pool mass to 1e-7 of gross transfer. Stop spatial interpretation with missing connections, less than 95% valid terrain, or a partition lacking input on one side. Compare volume-weighted concentrations of both sides separately on all starts. A consistent contrast warrants a partition trial, not a calibrated source or changed water.

## Results

The map puts 225, 224, 219 and 216 west of the median easting, with 103, 232 and 102 east. All 1,500 pool samples had valid elevations. The western share of sampled depth was 47.6% at +1 m and 46.4% at 0 m NAVD88.

Incoming western water averaged 468, 993, 709 and 622 µS/cm. The east averaged 311, 690, 542 and 499 on the same respective starts.

All 16,080 interval transfers at 102 agreed with the prior study. The tract tracer discrepancy was below 4 parts in 100 trillion of gross throughput. The pre-existing absolute water discrepancy was 4.8 to 5.2 parts per million of throughput.

## Physics

The west-to-east contrast is consistent with two different supplies. Its size comes from the model. The maps do not establish exchange speed.

## Prediction

All eleven control station trajectories reproduced exactly. No new forecast issued.

## Decision

Test two connected inventories. Retain the one-pool control for comparison.

## Limitations

Use only the existing four 2026 development replays starting September 3, October 3, November 2 and November 19. Observe the original restart and issue cutoffs. The first three use historical boundary forcing. November 19 stops after 332 hours with sparse Bacon samples. No later gauge assimilation, protected holdout, new forecast, production change or matched DSM2 conductivity forecast. Freeze the control and station receipts in bay_exchange_20261228/inputs.json and gradient-inputs.json, including their upstream water checks. Record further data hashes before scoring. Station errors use measured conductivity in microSiemens per centimetre.

False River and Dutch Slough have nearby gauges. No independent meter inside the modeled pool checked the assumed partition.

## Reproduction

Follow reproduce.md in tools/validation/bay_franks_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Test two connected inventories. Retain the one-pool control for comparison.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/franks-seven-openings-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/franks-seven-openings-20261228.json)
