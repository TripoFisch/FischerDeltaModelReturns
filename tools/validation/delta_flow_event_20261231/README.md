# Flood conditions and the danger of learning a date

The [previous flow study](../delta_flow_regime_20261231/README.md) showed that the final main-river flow changes separated earlier and later launches. We therefore required each test to include both choices within the full group and the later three-day group. This is a minimum check on identification. Even a pass would require fresh launches.

## Reading the methods

The prefix on each row gives the condition for changing the forecast. The suffix gives the response on those starts, either a steady slow level or a flow response with 25 hours of memory. Without support or outside the condition, the earlier lasting estimate stays in place.

* **range** tests whether the entire predicted change in log discharge stays smaller than the central 80 percent span of historical log discharge.
* **envelope** tests whether every predicted 25-hour mean stays within the smallest and largest supported net flows in the earlier blocks.
* **double** tests whether flow avoids doubling or halving at every lead relative to the initial 25-hour mean.

All flags use only measured histories admissible at launch and the fixed Sturgeon forecast. Each flag applies across the four-station corridor. Previous pulses and forecast weather can be tied to season, release and lead time, so it would be misleading to explain all score changes by river physics.

## Reproduction

Use the prior study environment with that directory and this one on PYTHONPATH. PRIOR contains the earlier regime forecasts. Use the same December 31 00 UTC snapshot and a new destination.

```sh
python -m pytest -q test_event_rules.py
python lock_event.py PRIOR/forecast.jsonl STORE/ledger/sf-bay-delta.sqlite NEW_FOLDER
python score_event.py STORE NEW_FOLDER
```

The **numerical** column records error checks alone. **variation** requires both decisions on each of the first two historical groups. No method qualified. The numbers in **coverage.json** are by launch, including missing evidence. The same measurement may serve more than one launch.