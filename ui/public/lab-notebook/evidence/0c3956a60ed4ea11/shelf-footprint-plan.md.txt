# Do the proposed atmospheric and coastal paths actually follow water?

How many coarse pressure grid points and candidate propagation segments land on mapped open water?

## Design

Check a bounded NASA MODIS view of central California for broad coastal geometry and public Natural Earth 1:10 million land polygons for coordinates. Plot the observed station and forecast grid locations without moving a single gauge. Calculate dry portions of each segment, distance to shore and wet or land support at cell centers. Use UTM zone 10N. Check the original shelf transport path and its straight-line gauge shortcuts. The imagery is historical visual evidence only and is not redistributed.

At each registered latitude test alternative 0.5° forecast cell centers progressing west from the original cell, no farther than 2° extra longitude. Select the nearest path with all centers at sea, no land crossing and at least 2 km clearance at centers and segments. If the initial path fails this rule, choose the connected alternative minimizing total additional westward steps and break ties from south to north. Two-kilometre clearance is a coarse-map sensitivity rather than a precise navigational distance.

## Evidence and decision

Record the source, map sampling and distance checks before comparing forecast errors. Estimate the distance separating each target gauge and the weather cell used for it. Keep the physical limitation of an inland weather sample even if the atmospheric field is defined there. A coarse outline does not validate a channel, depth, tide or parcel route.

## Calendar and protection

New study alongside Sturgeon 2.1.3 (d4fb95ab) using public NOAA coastal water, tide and meteorological records. The fit uses January 1 through December 27, 2020, the same 362 daily blocks as the previous harmonic fit. The only test calendar is 09 UTC every 21 days from January 5 through October 5, 2021 inclusive. Score hours 1–336, ending October 19 or earlier. Use 59 days of history before each launch, including late 2020 when needed. No post-issue measurements enter the predictors. Use no records after October 2021, no C97 holdout windows, no regional Delta data or other protected observations. The years were chosen before any data access for this comparison. Lock the proposed numerical intervention before measuring its accuracy. Preserve all unavailable inputs and any diverging source identities.

Historical gauge timestamps cannot prove timely availability or exclude retrospective corrections. These are reconstructions with dated weather inputs where supported. Published NOAA tidal harmonics are a historical-reference product, with no evidence of their original issue vintage. The GEFS atmospheric control is a forcing, not a competing tide model. No claims of a live forecast or an improvement to model discharge. No deployment.

## Limits

The clock is simulated. Historical CO-OPS observations may not reflect the data available then. Fourteen non-overlapping target windows capture few individual weather systems.

A globally generalized land mask cannot resolve the piers or inner coastline. The geographic audit is only for the offshore signal and coarse atmospheric forcing.
