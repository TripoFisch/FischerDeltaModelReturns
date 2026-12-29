# Do separate USGS instruments support the same reversal pattern?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bed-observed-independent-20261229.html) · Observed tidal shear and flow reversals · 2026-12-29 · completed

The independent USGS records show a summer lower-water flood lead in the bay. Winter behavior differs, and the river site had almost no opposed samples.

## Question

Are the directions of measured depth-dependent reversal stable across agencies, seasons and Suisun Bay channel locations?

## Method

Use the independently archived USGS 15-minute along-channel velocity, range, pressure depth and time arrays, convert fixed Pacific standard time to UTC and reverse the reported downstream sign. Restrict calculations to August 1–28, 2021, January 1–28, 2022 and August 1–28, 2022 UTC. Keep missing stations and periods explicit. Require a positive pressure depth, valid bins and allowance for surface interference.

Use the separate fixed near-bed and upper bands on the conservative wet profile and compare a moving depth-normalized description. Retain both flood and ebb directions, the moment of mean slack and paired sign reversals. Test heading sensitivity by rotating the independent cross-channel component, depth alternatives, and coarser timing when supported. Compare harmonics and all event signs separately. Keep the distinct dates, sites, bin widths and cadences separate from the NOAA results.

## Measured

Use the same direction and support rules as the NOAA check. Avoid a claim of resolved event ordering at the 15-minute cadence when individual timing brackets overlap. Report unavailable sites and unsupported weeks, differences between tidal directions and any seasonal change. Never combine these field records into an issued forecast score.

## Results

CM24 lower water led 54 of 54 paired August 2021 flood turns and 53 of 53 in August 2022, with median leads of 27.25 and 39.02 minutes. The January 2022 flood estimate was 11.53 minutes, below one 15-minute sample. Upper water led the January ebb by 27.01 minutes.

At CM31 the August 2022 flood lead was 45.60 minutes. Ebb ordering was unresolved and changed sign when the upper sampling band moved with depth. No January direction met the consistency test there.

At TOL in January 2022 only 0.04% of samples showed opposite currents in the two bands. The medians were +4.27 and +1.14 minutes, too small to resolve. Three of the nine planned station periods were unusable.

## Physics

The repeated summer signal is consistent with different transport at depth. The same instruments show why a phase inferred for one season does not define another.

## Prediction

No issued forecast, salinity comparison or co-located interagency time series was used.

## Decision

Keep separate station, season and direction checks. Do not impose a Suisun correction at Toland Landing.

## Limitations

The reported downstream sign and fixed standard clock need no fitted time shift. ADCP range is relative to the instrument, not a surveyed bed elevation. Do not equate sites from similar names alone.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep separate station, season and direction checks. Do not impose a Suisun correction at Toland Landing.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bed-observed-independent-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bed-observed-independent-20261229.json)
