# Does sunlight and stored heat explain the cooling the air-anomaly forecast missed?

Can a water column with an absolute air–water heat imbalance resolve the November cooling without a site-specific correction?

## Design

Treat the four Alviso launches as development, with known station and reforecast outcomes. Keep 14 days before each launch for training and predict the next 14 days. Use observed water only before 00 UTC on the 15th and 29th of November 2016 and March 2017. Reuse the same GEFS control forecast times and temperatures. No observed future weather. Keep all fitted solar and tidal cycles, but remove the fitted intercept and initialize a slowly evolving temperature from the last 24 hours after subtracting those cycles.

The primary slab is 2 m deep with volumetric heat capacity 4.18 MJ/m³/K, 30 W/m²/K atmospheric conductance, net solar absorption of 50% of daily mean top-of-atmosphere sunlight and 100 W/m² other fixed losses. Use the [FAO daily astronomical geometry](https://www.fao.org/fileadmin/user_upload/faowater/docs/ReferenceManualETo.pdf#page=23). Hold each forecast day’s mean air and daily flux fixed for its 24 hours. Integrate exactly over 15-minute steps, then add the unchanged periodic component at actual reading times. This sketches the [equilibrium-temperature concept](https://pubs.usgs.gov/wri/1982/0005/report.pdf#page=14). The fixed flux scenarios here are assumptions, without observed radiation, clouds, humidity or wind. They are not site calibration.

Keep as separate alternatives a slower 6 m slab, a 1 m slab, no net solar and other flux term, and fixed-loss and sunlight sensitivities at ±25 W/m² and ±0.1 absorbed fraction. Test a 50/50 mixture of the 2 m and 6 m outputs. Compare the previous station-only and weather controls including persistence, 24-hour and 14-day means, simple mixed oscillations, 48 and 168 h initial offsets, day-one air response, fortnight24 and short.

## Evidence and decision

Require the primary to improve pooled error over the strongest pooled control in both seasons at each site family. Require no individual launch or week-two loss over 0.1°C from that control, no hot or cold cumulative degree-hour regression and no pooled loss under nearby forcing cells or six-hourly common air. Report any faster or slower choices independently. No retuning from Alameda or San Francisco.

## Calendar and protection

Research-only extension using Sturgeon 2.1.3 and one CPU with a 3 GiB limit on the local Proxmox guest. Use 1 November to 13 December 2016 and 1 March to 12 April 2017, no 2025 or protected field dates, no C97, model or release writes. The Alviso and GEFS records were previously examined. Keep the first trial there separate from Alameda and San Francisco, where thermal observations remain unseen until a method file and decision are frozen. This is a reconstruction using a retrospective weather model. It cannot establish an issued forecast win.

## Limits

The equilibrium closure excludes advection, precipitation, variable shortwave, explicit latent heat and temperature stratification. The model estimates a point reading and has no direct measurement of its chosen water depth.
