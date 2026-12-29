# One station, three possible requests

The [USGS station listing](https://waterdata.usgs.gov/monitoring-location/USGS-11406870/) describes a reservoir. The temperature label does not tell us how often a sample was taken or where the withdrawal draws water. Follow the continuous series convention in [Sturgeon's adapter](../../../python/fdmr_adapters/usgs.py) using catalog statistic 00011 and water-temperature parameter 00010.

If and only if the catalog yields a single instantaneous series, check reservoir water data for June 11–23 in 2024 and 2026. A bounded script shares the anonymous slot with the field visit comparison. There are no retries. Check response completeness and timestamps in UTC. Keep thermometer identity and published quality information. Never interpolate isolated visits into supposed hourly measurements.

If coverage is adequate, compare [the lower Feather thermometers](../bay_spawn_exposure_20261229/shoreline.md) under both CDEC summer clock assumptions. The reservoir remains distinct from the afterbay outlet. No causal attribution from similarity. Missing support closes the conditional tests without scoring.
