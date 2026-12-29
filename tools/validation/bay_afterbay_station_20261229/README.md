# The USGS reservoir record cannot initialize a modern hourly forecast

The [catalog response](sources.json) has two water-temperature series at USGS-11406870. They report daily maxima and minima from May 24 through September 30, 1968. Both use degrees Celsius. There is no instantaneous series under the registered temperature parameter. The [USGS station history](https://wdr.water.usgs.gov/wy2005/pdfs/11406870.2005.pdf#page=1) also associates reservoir temperature records with 1968.

We made one request. The [planned conditional requests](design.md) for June 2024 and June 2026 required a matching instantaneous series. Neither was made. We had zero eligible hours to compare against the lower Feather thermometers and no support for evaluating a discharge-temperature forecast at six or 24 hours. This test says nothing about other agencies' internal sensors or occasional field measurements.

The [public monitoring location](https://waterdata.usgs.gov/monitoring-location/USGS-11406870/) covers the reservoir. A thermometer in the outlet channel would address a different question about water entering the river. USGS lists [the outlet separately](https://waterdata.usgs.gov/monitoring-location/USGS-11406920/). Any test of earlier outlet observations must keep historical operating conditions separate from modern forecasts.

**Decision.** Leave the forecast inputs unchanged. Do not infer a modern temperature series from a parameter label or mix archival daily values with later spot measurements. See the [reproduction instructions](reproduce.md) and [checksums](receipts.json).
