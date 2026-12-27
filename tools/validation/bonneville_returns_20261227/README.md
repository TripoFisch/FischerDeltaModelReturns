# Did the forecast of returning salmon help predict passage at Bonneville?

**It made the second week worse in three of four falls.** We used
the state's spring expectation for adult fall Chinook entering the
Columbia River to scale the passage calendar at Bonneville Dam.
Under the three-day reporting assumption, the second-week error
rose from 3,893 to 4,362 adults per day. With seven days of delay,
it rose from 3,944 to 4,503. Only 2024 improved in both tests.

These are **fish counted at the dam**. Fish entering the river
mouth can take different routes, arrive on different dates or
never reach Bonneville. This result cannot tell us the odds of
catching one. We found no verified comparison forecast for the same
daily passage counts. All predictions in this table are historical
calculations. The public fishing rules remain unchanged.

## How far off were the counts?

For each year we calculated root mean square error in adult Chinook
per day. The table gives the average of those four yearly errors.
The calendar uses the prior decade by date. The recent rule uses a
smoothed calendar adjusted for the most recent seven available
counts. The annual rule rescales the smoothed calendar to the expected
return. The combined rule also uses the recent counts.

| Reporting delay | Days ahead | Last count | Calendar | Smoothed | Recent | Annual | Combined |
|---|---|---:|---:|---:|---:|---:|---:|
| Three days | 1–3 | 5,521 | 3,791 | 3,716 | 3,693 | 4,509 | 3,794 |
| | 4–7 | 6,363 | 3,770 | 3,694 | 3,901 | 4,484 | 4,136 |
| | 8–14 | 8,469 | 3,634 | 3,570 | 3,893 | 4,364 | 4,362 |
| | 14 alone | 9,303 | 3,527 | 3,484 | 3,746 | 4,268 | 4,325 |
| Seven days | 1–3 | 6,574 | 3,791 | 3,716 | 4,174 | 4,509 | 4,347 |
| | 4–7 | 8,049 | 3,770 | 3,694 | 4,207 | 4,484 | 4,527 |
| | 8–14 | 9,724 | 3,634 | 3,570 | 3,944 | 4,364 | 4,503 |
| | 14 alone | 10,434 | 3,527 | 3,484 | 3,794 | 4,268 | 4,422 |

The combined method reduced average day 14 bias from +582 to
+254 adults with three days of delay. The middle 80% of misses
shifted from −866 to +4,661 adults to −1,122 to +3,698. Larger
errors outside that range still matter. The average absolute
miss in the total number over two weeks grew from 20,104 to
24,678 adults, or from 22,329 to 28,360 with seven days of delay.

| Year | Scale applied to the calendar | Week two, recent | Week two, combined |
|---|---:|---:|---:|
| 2022 | 0.642 | 4,121 | 5,170 |
| 2023 | 0.830 | 4,873 | 4,890 |
| 2024 | 0.955 | 4,319 | 4,182 |
| 2025 | 1.362 | 2,260 | 3,207 |

The year table assumes three days of reporting delay. See [all
daily and annual errors](passage.json) for both assumptions.
Each year's change in scale uses the four previous complete
seasons. We divided their total counts at the dam by their total
spring forecasts for the mouth. Multiplying by the new year's
spring forecast gives a predicted season total. This ratio also
depends on how accurate the previous forecasts were. It cannot
identify the fraction of a run surviving to the dam.

## Evidence and reproduction

The [registered plan](protocol.md) is dated December 27 UTC,
revision `d3c7d7a58e553bc375a945265d0a8a873b2ec40d`. We used the [agency forecasts
verified for Buoy 10](../buoy10_returns_20261227/support.json) for 2018–25,
and [Bonneville daily adult counts and source checks](../bonneville_20261227/README.md)
through 2025. We verified all original file digests and repeated the
[earlier fall controls](../passage_analogues_20261227/README.md)
before the new calculation. We did not access 2026 passage.

Each forecast starts on a local calendar date. We used 324 starts
across 2022–25, covering 376 distinct target dates. Overlap reuses
many of the same measurements. Those dates and the archive have
been studied before. Reporting delays are assumptions, and counts
may have been revised. A lower historical miss would still require
independent testing. No alternative population definition or new
coefficient was selected after the failure.

In this folder run `python -B passage_returns.py` to verify saved
decisions. For a full recomputation add the path to the original
2005–25 DART CSV directory as the last argument. Individual counts
are omitted from the repository. Run the [offline tests](../../../python/tests/test_bonneville_returns.py)
with pytest.
