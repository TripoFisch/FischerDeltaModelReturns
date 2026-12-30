# A separate instrument over the same seasons

Keep the earlier USGS 11453000 daily flows and terrain. Use January through May
2006 and 2011 only. All dates here are open Yolo floodway development data.
Use every Landsat 7 Collection 2 L2 scene intersecting the gauge point. Require
valid QA over at least 65% of the same 3 km by 1.98 km window and measured
daily discharge. Do not fill missing scan lines or absent flows. Check a stricter
80% threshold. If fewer than four dates clear the main test, record insufficient
support even if some scores are promising.

Train solely on the earlier Landsat 5 usable dates in OTHER years including
1998. Reuse daily flow and three-day delay with one- and seven-day controls,
nondecreasing area interpolation, average wet area, ground height, fine NW
activation, historical inundation and flat-only tie resolution. Also compare
with the last earlier clear Landsat 7 scene in the same winter, using shared
pixels. Keep chronological and retrospective evidence distinct. Compare on
the same pixels for all methods. Challenge QA water with visible green versus
near and shortwave infrared on screened pixels if available.

Require the delayed response to improve absolute area error and spatial
mismatch against direct flow, other years' mean and the last image on shared
pixels. Separately require a spatial placement gain at fixed area versus
both raw ground and fine NW activation for both scene thresholds and infrared
alternatives. Report regressions and visibility. No actual forecast, new
opening, level, pump operation or field decision is inferred.
