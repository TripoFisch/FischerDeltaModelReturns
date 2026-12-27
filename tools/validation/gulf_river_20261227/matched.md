# A daily 14-day comparison with National Water Model streamflow

27 December 2026 UTC on `e9276b787dab32a64798438127ec063095722b6a` after the [version screen](gauges.md)
and [archive check](archive.md). No historical errors have been
computed on these cases. Use only the passing locations, Baton Rouge
07374000 (reach 19088319) and Belle Chasse 07374525 (22798749).
Use all six and seven eligible starts respectively. Do not route
between them. Simmesport failed the coverage minimum. The USGS
locations have NOAA gauge links to those reaches. Their representative
coordinates differ. This tests reach guidance against gauge readings,
not exact sensor collocation or a released Sturgeon forecast.

Use the archived NOAA long-range ensemble, members 1–4 independently
verified by ID, valid time, reference, unit and metadata. Average
the four flows equally, once per cycle, in m³/s. Retain file hashes,
range hashes for partial records, access and last modification
receipts. Only the part of a file covering identification, metadata
and flow need be transferred. Use 00 UTC model reference times and
00 UTC targets at 24, 48 and every 24 hours through 336. Require
all members in the public archive with last modification no earlier
than initialization and at least one hour before target. Drop an
entire start on incomplete delivery and report it. Require six
complete starts in three months per site after this check. Never
replace failed dates. Do not equate nominal cycle and delivery.

Match the exact USGS flows at the same daily valid times. Use only
observations and versions available at initialization according to
the [frozen historical screen](discharge.json), with two and six
hours of delay tested independently. Do not use later observations
as inputs or the target reach forecast as a predictor. Compare a
held reading against the NWM mean and one local Sturgeon research
calculation. This is a separate sensitivity to large river changes
after the [short memory test](../field_outlook_20261227/flow-memory.md).
Take the last measured flow and its difference from exactly 24 hours
earlier. Let the current rate of change decline exponentially over
one day. At lead h hours after the last reading, add the 24-hour
change multiplied by 1 − exp(−h/24). Cap the signed adjustment at
half the latest flow in either direction. Never fit coefficients
to these occurrences. No operational Sturgeon issue at the same
initializations is assumed. Its historical score remains separate.

Report days 1–14, bands 1–3, 4–7 and 8–14, each start, RMSE, bias,
empirical 10th and 90th percentiles of signed errors and distinct
times. Show agency delivery delay and possible repeated targets.
Passing requires at least 5% lower RMSE than the held control and
NWM in every band at both delays, lower RMSE in a majority of
starts by band, no day worse by more than 5%, and adequate coverage.
Only consider a new forward test on passing. A failure cannot
justify a setting change. Do not give points for a longer horizon.
