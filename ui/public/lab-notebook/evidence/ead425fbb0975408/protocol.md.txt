# Real-world forecast and fishing checks · December 27, 2026 UTC

Start from revision 94cb64c47282d4a0cc24044326f040103ede155b. First record
what was issued, what can be verified, and what input actually drove it.
Preserve all historical issues and use only read-only source archives.
Separate hindcasts, operational forecasts, input forecasts and observations.
Keep every failed case. This phase can select a follow-up experiment. It
cannot switch an operational model.

## River forecasts and weather

Use the 30-day window ending December 27 at 06:00 UTC from the [complete
forecast test](../forecast_horizons/fortnight.md). For every available
complete forecast at each river station compare squared errors with
the last measured flow captured at the time, paired on common targets.
Report days 1, 2–5, 6–10 and 11–14. Check native forecast source, horizon,
continued values and availability of weather, upstream reservoir releases
and repeated flows in the actual system. Do not mix a current cycle's
provenance into earlier forecasts. Test whether a late increase in errors
is widespread across issue dates or concentrated on a few flows. State the
number of issue dates and avoid treating overlapping periods as independent
events. Keep unit-specific errors separate. See issues [219](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/219),
[236](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/236) and
[267](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/267).

## Fish, fishing and water temperature

For all nine regions inventory the actual published biology and water
temperature fields, sampled locations, runtimes, lead times and missing
observations. Check whether a missing temperature silently earns a high
fishing rating, whether the displayed rating is habitat or catch, and which
series are evaluated by the forecast ledger. Look for independent catch
and effort or fish passage observations, respecting data-use restrictions.
Distinguish field support for a seasonal rule from a held-out forecast.
No inference about angling success from salinity alone. See issues
[147](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/147) and
[264](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/264).

Check the archived 2015–24 survey comparison and the field temperatures
available to test it. Keep the existing geography, sampling depths,
time matches and survey exclusions. Verify the availability of a Sturgeon
water temperature calculation separately from the archival DSM2 proxy.
Do not replace missing observations with modeled inputs, tune on verification
readings or substitute climatology for a measured score. Record availability
of thermal and weather inputs separately. See issues
[205](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/205) and
[297](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/297).

## Selection for follow-up

Start with problems that affect multiple stations or forecast days and
those that prevent a fishing or habitat test. First fix any evidence or
matching faults. Register each subsequent candidate and its quantitative
acceptance rules before reviewing outcomes. Require accuracy relative to
observations and named competitors on the actual common sample. Show missing
competing forecasts explicitly. Never treat availability as accuracy.
