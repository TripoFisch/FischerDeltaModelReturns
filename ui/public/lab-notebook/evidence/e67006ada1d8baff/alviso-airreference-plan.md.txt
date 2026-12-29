# How much forecast air cooling is already in the starting water temperature?

Can isolating departures from the slower atmospheric state avoid the extra cooling in a first-day air reference?

## Design

The first registered weather response failed on the second 2016 issue. Both weather tests were cold overall. The second had an initially warm water residual already relaxing toward zero. Test three alternatives before examining any 2017 field values. Reuse the original masks, seven-day split, temperature cycles and weather files unchanged.

Start from mixed_relax. First use the 24 hour trailing air mean minus the 14 day forecast mean instead of the first day alone. The whole modeled path is assumed known at launch. Second subtract the mean over the past 96 hours, extending it to launch using the first forecast day mean. The shorter average uses the same start rule, and the response sees only earlier forecast leads after that initialization.

Third treat the modeled equilibrium of the water at launch as its measured residual from the periodic model. Translate forecast air changes away from day one at quarter strength. Relax the water itself toward this moving target, then allow the forcing memory to decay with a 72 hour scale as the starting condition loses relevance. Avoid imposing the local initial relaxation twice. For each of the three alternatives test 24 and 72 hour response times with fixed gain 0.25.

## Evidence and decision

Freeze the lowest pooled 2016 RMSE among methods better than mixed_relax at both launches. If none qualify retain the lowest only as a descriptive contrast. As in the heat plan require ≥5% pooled improvement, each site improving, no issue losing more than 0.10°C, stable clocks and forcing including nearest and six-hour sensitivity and smaller pooled absolute degree-hour error over complete issues. Record that the design follows two known development results.

## Calendar and protection

Sturgeon 2.1.3 on the designated local Proxmox guest, one CPU and 3 GiB. Use only the archived 2016–17 Alviso stations and at most eight bounded HTTPS GRIB files from the public NOAA GEFSv12 retrospective bucket, capped at 260 MB total. Separate offline numerical analysis from public retrieval. No further USGS requests, 2025, C97, protected dates, current operational data, publication or deployment.

## Limits

These are alternative assumptions for meteorological forcing of a point temperature. Use of a modeled fortnight mean is possible with a complete reforecast at launch but not a forward heat integration using earlier leads only.
