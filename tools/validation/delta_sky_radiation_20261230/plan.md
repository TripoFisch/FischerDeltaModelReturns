# How much forecast sunlight was available for each of the seven open Delta issues, and does the point extraction match the original forecast energy?

Use only the seven earlier weather starts and their exact NOAA GFS cycles. Request the Open-Meteo single-run GFS global extraction for MTR 116,114 with the same grid choice and disabled elevation adjustment. Use downward shortwave irradiance averaged over each preceding hour. Retain only intervals inside the 14-day issue horizon with both original surface and atmospheric publication support. Distinguish changes in native cadence and verify energy over native averaging windows.

Directly decode NOAA surface DSWRF on the same Gaussian grid at early and late six-hour blocks for each cycle, including 18 September. Prioritize daytime values and include a sunset or night check. Check whether downward longwave is supplied at that point. Keep it out unless equally supported. Never substitute radiation above the atmosphere or retrieved observations. No thermal model here.

Require correct units, monotonic exact UTC clocks, valid finite flux and predating source plus index timestamps. Compare each selected six-hour mean with a predeclared tolerance of 5 W/m² or 3 percent of original flux, whichever is larger. Retain and document failures. If hourly extraction cannot be qualified, investigate direct native intervals or coarser GFS separately with explicit location and support, without relabeling grids.

Report real support, valid intervals, publication margins, air-side variable meaning, direct sample errors, native cadence and driver hashes. Stop for failed timing, unknown units, unverifiable source or missing support. Withhold unverified longwave and any unsupported endpoint. No model changes, production access or protected tests.

Use the [six initial cycles](../delta_sky_runs_20261230/driver.json) and [18 September](../delta_sky_extra_20261230/driver.json). Sample model hours 18 and 342 on each case plus hour 336 for 18 September and hour 330 on the November 19 cycle. Only the registered seven weather windows may be assessed. Use a private cache. Provide no issued forecast or skill verdict.
