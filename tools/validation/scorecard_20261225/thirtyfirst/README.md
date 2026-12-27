# Old River and Sutter Slough, 27 December 2026

**Promote the Old River starting condition only.** Both Old River gauges
improved across all four main sets of starts. Sturgeon now beats DSM2 by
more than 5% at 18 of 31 salt records, up from 16. The number of outright
wins stayed at 30. Holding the last reading still beats Sturgeon at
17 of the 24 records with complete data, including both Old River sites.

## What changed

Saltier water in the parallel branches could flow back into Old River
after the earlier starting adjustment. The new calculation uses the same
25 hours of pre-issue Highway 4 readings to initialize both paths and the
West Canal approach. We increased the distance along the water at which
the correction drops to 37% from 10 to 20 km. Water, junction rules,
boundary forecasts and subsequent transport are unchanged. Bacon Island,
Holland Cut and Middle River supply no readings to the selected change.

Conductivity is a salt indicator. The table gives root mean square error
in µS/cm over hours 6–119. Smaller is better.

| Meter | Prior | Selected | DSM2 | Last reading |
|---|---:|---:|---:|---:|
| Old River at Highway 4 | 95.49 | 78.34 | 120.24 | 15.06 |
| Old River at Bacon Island | 108.29 | 99.02 | 113.93 | 19.57 |
| Holland Cut | 102.03 | 99.01 | 103.37 | 73.20 |
| Middle River | 15.65 | 15.77 | 17.96 | 26.75 |

The positive mean errors fell from 91.72 to 72.44 at Highway 4 and
103.48 to 92.53 at Bacon Island. Excess salt still returns. By hours
48–119, mean errors were +94.4 and +114.6 respectively. Middle River
got slightly worse but stayed within the [predefined limits](protocol.md).
The worst increase in any station and lead band was 2.98% on the later
repeat. The [wider trials](selection.md) exceeded 5% and were rejected.

## Scope and comparisons

These are replays of overlapping periods with shared water inputs.
They include dates used to choose the channel boundaries. Retain the
original as-issued forecasts and the separately locked future check.
A win compares unrounded errors at the same meter on the same readings.

| Starts | Pairs | Wins vs DSM2 | Wins vs holding steady | Error reduction Highway 4 / Bacon Island |
|---|---:|---:|---:|---:|
| Ten first starts | 23,192 | 30 | 7 | 18.0% / 8.6% |
| Ten later starts | 19,570 | 28 | 6 | 18.6% / 8.3% |
| Five intervening dates | 17,595 | 29 | 9 | 15.0% / 8.6% |
| Same five, evening | 17,585 | 29 | 7 | 19.7% / 12.2% |
| Four short December 26 checks | 506 | 23 | 12 | 29.9% / 9.6% |

The last row has just 142 distinct meter readings. The median primary
error was 94.05% of DSM2's, down from 95.00%, and about 143% of holding
steady in both versions. Starting the clock at publication instead of
issue leaves 29 DSM2 and seven persistence wins on the primary dates.
Among 14 salt records away from starting gauges, 13 beat DSM2. Port
Chicago remains behind.

## Sutter Slough

Both models still exaggerate the tidal response. The gauge recorded
downstream flow throughout both windows. On December 5–10, the modeled
flow at the gauge location had a fitted 12.42-hour amplitude of about
50 m³/s against 10 measured. At Steamboat Slough those estimates were
73 and 66. This diagnostic fits a constant plus sine and cosine pairs
at 12.4206 and 23.9345 hours. The formal test retains the original
channel-end average. CDEC reports negative discharge and velocity at
[Sutter](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=SUT)
in May, so a permanent one-way constraint would discard real reversals.

| Period | Measured samples | Upstream samples DSM2 / Sturgeon | Sturgeon spells | Error DSM2 / Sturgeon (m³/s) |
|---|---:|---:|---:|---:|
| December 5–10 | 576 | 95 / 99 | 9 | 45.09 / 45.23 |
| December 15–25 | 1,056 | 257 / 257 | 20 | 50.74 / 50.84 |

Narrowing the entrance and adding resistance on the link to Steamboat
reduced later wrong signs to 250 and error to 49.03 m³/s. The mean error
worsened from −17.95 to −18.29 m³/s. None of the seven alternatives
met the [fork criteria](../thirtieth/fork-check.md) on both windows.
Keep the original hydraulics. Compare synchronous water levels and
velocity through the Elk and Miner junctions before changing the
division of tidal flow.

The [fixed-lag comparison](sutter-hold.csv) uses the exact gauge reading
6, 24 or 48 hours earlier within the same window. In the 960 later
24-hour pairs, Sturgeon scored 51.53 m³/s, DSM2 51.43 and the earlier
reading 7.06. This is a diagnostic on historical flow. It assumes
instant telemetry and does not count toward the 24 salt records.

## Reproduce the checks

* Run `python audit.py` here with the standard library. It checks all
  78,448 matched rows against [the previous archive](../thirtieth/),
  both clocks, all station and lead bands, the starting inventories and
  water hashes. The largest unexplained share of starting salt was below
  1.2 × 10⁻¹². A separate replay with the selected TOML configuration
  reproduced all 78,448 trial values and the 34 inventory logs exactly.
* To run transport, use `python run_salt.py REGION CASE LEDGER NEW_WORK`
  with the original inputs and runner environment described in the
  [preceding replay](../thirtieth/README.md). The lagged Grizzly record
  and saved issue inputs are identical. Use the [same gauge pairing](../twentyeighth/pair.py).
  In `matched.csv.gz`, `banks` and `verified` are the releases before
  and after the Grizzly changes. `promoted` is the selected calculation.
* Run `python water_scores.py` with NumPy to regenerate [the flow and
  level results](water-scores.csv) from `water-trials.zip`. It checks
  each time, reading, DSM2 and control against the previous archive.
  Stage errors remove only the mean for each meter. Flow keeps its sign.
  The [test transformations](water_setup.py) apply once after reading
  each archived network. `throat` reuses the narrower section on 379,
  `junction` raises resistance on 382 and `bed` combines the two.
  `sub` tests conveyance in parallel strips on 379–381. `core` limits
  through-flow on 382 using the narrowest width and `compound` combines
  these last two. `spacing` checks a 400 m maximum step near the fork.
  The section sensitivities are hypotheses, not survey corrections.
