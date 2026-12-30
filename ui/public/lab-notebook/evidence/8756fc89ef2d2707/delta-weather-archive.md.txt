# Does the weather archive support a forecast test?

December 30, 2026. Inspect the development issue bundle and its separate observation archive only. Use the same six origins as delta_quality_paths_20261230. Match the forecast series, field and site actually used by delta.weather. Check whether issue, retrieval and target times can be separated and what remains after excluding every forecast issued or retrieved after each origin. A multi-day archive of observed weather is not evidence of forecast availability.

Separately test a synthetic partial weather stream and a stale forecast. Confirm the boundary between measurements, supplied forecasts and missing-weather fallback. A forecast ending on or before issue cannot count as future weather. Require at least one actual future value for each field reported as forecast. No repair until tested with the interface used by real runs. All scientific conclusions to remain separate from issued prediction skill.
