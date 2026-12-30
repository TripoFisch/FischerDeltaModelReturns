# Can a separate September weather run extend the Delta heat test?

Only use the documented open 18 September 2026 start, 08 UTC. Select the GFS cycle at least six hours before the issue, as in the six previous open runs. Apply unchanged atmospheric and native surface source publication, grid, coordinate, units and target checks. Use the MTR 116,114 location and nearest Gaussian GFS global cell. No observational data or solver results in this experiment.

Check actual source and index timestamps for 112 native three-hour slots. Compare NOAA surface GRIB2 values at model hours 18 and 342 to the dated point extraction. Require air agreement within 0.3 °C and check vector wind, humidity-derived dew point and final cloud intervals independently. Record exact support, driver digest and repeated offline checks. Withhold a weather driver on unavailable sources or failed timing, units or temperature checks.

Keep the historical issue fixed to Unix 1789718400 and the existing [September heat control](../delta_bed_heat_20261230/september.json). The issue is previously studied. No other openings or future gauge data. Stop if the issue changes or the source arrives too late. No physics promotion.
