# Which channel did we compare at each Delta gauge?

The active forecasts agree about where to sample Prisoners Point and Montezuma Slough. The historical score includes earlier Montezuma forecasts from the opposite side of a gate. The channel inventory also has two different uses for Prisoners Point. We kept the original scores and changed no forecast or station.

## What we traced

The [sparse tide study](../delta_sparse_tide_20261231/README.md) required the archived position to agree with an earlier channel register before applying a correction. We traced the discrepancies back through both December 31 forecast grids, the map readouts, the raw forecast ledger and the station metadata. Array slots start at zero. A channel identifier represents a waterway and need not equal its slot.

| Gauge | December 3–16 paired starts | December 31 forecast | Evidence |
| --- | --- | --- | --- |
| [Prisoners Point](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=PPT) | Slot 41, channel 42 | Slot 41, channel 42 | The CDEC location is 222 m from the centerline of 42 and 1,332 m from 41. |
| [Montezuma Slough at Roaring River](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=MSL) | Slot 492, consistent with channel 529 | Slot 483, channel 512 | Channel 529 comes within 1 m but is inside the controlled intake. The configured channel 512 is 39 m away on the slough side. |
| [Holland Cut](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=HOL) | Slot 104, consistent with channel 117 | Slot 104, channel 117 | Channel 117 is 88 m away. The older slot 105 corresponds to channel 118, about 717 m away. |

The 551 reference channels appear in the same order in all six earlier [section inventories](../bay_reaches_20261229/analogue-shape.csv) and on the delivered Sturgeon grid. Sturgeon adds channels 902 and 903 at the end. Historical slots are exact ledger values. We infer earlier physical IDs from that common order because a complete grid for every earlier publication was unavailable.

The first six reference launches used slot 483 at Montezuma and slot 105 at Holland Cut. On November 28 at 06:15 UTC they switched to 492 and 104 respectively. The final Montezuma switch back to 483 occurred on the December 26 cycle at 21:15 UTC, published at 22:11:02 UTC. Both models used 492 for the previous 20:45 cycle. The [station configuration](../../../regions/sf-bay-delta/overlays.toml) now specifies 512 and keeps the distance limit. The gate makes proximity alone unreliable.

All 41 comparable coordinates agreed with the 43 archived CDEC pages after checking the page hashes. Two codes, CSE and JER, had no identical code in the compared map or additional verification list. We did not equate similarly named stations. We have no repeated field survey proving whether any sensor moved. The evidence establishes changes to model assignment.

## How the comparisons work

The [map](../../../python/fdmr_runner/overlays.py) and [forecast recorder](../../../python/fdmr_runner/ledger.py) consult the same station lookup across all available reaches. An explicit waterway takes precedence over the nearest eligible line. Flow and sediment checks have their own channel lists. Running on an isolated Delta grid would put two additional Collinsville checks on the Delta. The complete snapshot assigns Collinsville temperature to the Bay and supplies no modeled conductivity at that station. We used the full grid for both models.

We replayed the December 31 01:15 UTC snapshot with all 19 reaches. Each model reproduced the same 59 Delta assignments and its own 48 displayed values after rounding. Those values include 23 conductivity, 23 temperature and two salinity readings. We checked the six flow and five turbidity-based sediment assignments by channel. We verified structural eligibility for another 17 conductivity sites by supplying only a presence flag and unit to the location test. This does not establish observation availability.

The [verifier](../../../python/fdmr_runner/contest.py) matches on physical source and station, reach, quantity, field, conversion, unit, issue time, target and observation time. It deliberately permits different array slots across model grids. We separately checked 4,359 shared issue and field assignments, and every shared slot agreed. This cannot detect a mistake common to both models.

Exactly one of the 30 [matched scorecard records](../delta_halfday_20261231/README.md) used a different slot from the December 31 forecast. All 2,243 Montezuma conductivity comparisons from the 24 earlier publications retain slot 492. They measure those historical forecasts. Wait for corrected launches to mature before judging the current slough assignment.

## Before enabling the older assimilation method

The [Delta configuration](../../../regions/sf-bay-delta/dsm2.toml) has two distinct uses for station data.

* The active [salt restart](../../../python/fdmr_runner/shadow.py) reads the shadow salt_start list. It used 25 hours at channel 42 in the 01:15 cycle. In a later cycle it kept the same location but skipped the change with 21 hours and an insufficient or stale data flag. The salt clock belongs to the Delta reach. It can differ from the overall cycle.
* The older assimilation table is disabled. Its held-out Prisoners Point location comes from the historical DWR output specification for channel 41, 4,493 feet from the upstream end. That position is about 1,397 m from the CDEC coordinates. Its held-out label applies only inside that analysis. Prisoners Point supplies an active salt restart, so it cannot be called independent validation of that restart. The [additional verification checks](../../../python/fdmr_runner/delta.py) reuse only an explicit list from the older catalog. Prisoners Point is absent from that list.

Before turning that analysis on, preserve the historical DWR definition separately. Verify a modern sampling point and hydraulic distance on 42 against the actual sensor, with field confirmation at the junction. Recheck Grizzly Bay too. Its nearest point on 572 is roughly 32 m away but the archived sampling position is 1,082 m away. Confirm the gate side at Montezuma. Keep evaluation gauges out of every active initialization path during independent tests. Run a separate, prospective comparison with concentration and salt balance checks.

The use flag controls which feeds the runner requests. The [analysis helper](../../../python/fdmr_runner/assimilation.py) for_run does not check that flag itself. We found no active forecast call to it in the reviewed Python packages. An integration would need an explicit guarded call and a test that the disabled path leaves starts alone. Avoid applying both corrections to the same water.

## Reproduce

The small regression suite checks the archived results, the current station configuration and the December switch. The full replay also requires the frozen store, the complete December 31 01:15 publication including its Sturgeon version, the captured station pages and metadata, and the 04:45 Sturgeon index. Use the repository root and an unused output folder.

```sh
q=tools/validation/delta_gauge_element_20261231
export PYTHONPATH="python:$q"
python -m pytest -q "$q/test_gauge_mapping.py"
python "$q/replay_mapping.py" . "$store" "$archive" "$geometry" "$later" output
```

* points.csv records the full-grid replay. A blank display comparison means the check was by channel alone.
* coordinates.csv gives source hashes and distance tests. archive refers to the earlier DWR station catalog. closest measures distance to a centerline.
* history.csv groups original slots by model and quantity. First and last dates are bounds and need not form an uninterrupted run.
* switches.csv preserves individual cycle and publication times for the three sites. Blank publication times lack a receipt.
* scorecard.csv preserves matched support and compares the historical and current slots.
* summary.json separates the two restart clocks, extra structural checks and counts.
