# Do the proposed atmospheric and coastal paths actually follow water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shelf-footprint-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The original weather line crosses 138 km of mapped land. Two alternative lines keep all segments over water.

## Question

How many coarse pressure grid points and candidate propagation segments land on mapped open water?

## Method

Check a bounded NASA MODIS view of central California for broad coastal geometry and public Natural Earth 1:10 million land polygons for coordinates. Plot the observed station and forecast grid locations without moving a single gauge. Calculate dry portions of each segment, distance to shore and wet or land support at cell centers. Use UTM zone 10N. Check the original shelf transport path and its straight-line gauge shortcuts. The imagery is historical visual evidence only and is not redistributed.

At each registered latitude test alternative 0.5° forecast cell centers progressing west from the original cell, no farther than 2° extra longitude. Select the nearest path with all centers at sea, no land crossing and at least 2 km clearance at centers and segments. If the initial path fails this rule, choose the connected alternative minimizing total additional westward steps and break ties from south to north. Two-kilometre clearance is a coarse-map sensitivity rather than a precise navigational distance.

## Measured

Record the source, map sampling and distance checks before comparing forecast errors. Estimate the distance separating each target gauge and the weather cell used for it. Keep the physical limitation of an inland weather sample even if the atmospheric field is defined there. A coarse outline does not validate a channel, depth, tide or parcel route.

## Results

Three original air-pressure samples have inland centers. The reference at 38° N, 123° W is roughly 690 m inside the coarse mapped coast. It remains an atmospheric measurement location.

Moving three samples one half-degree west gives at least 4.3 km clearance. A further half degree west gives at least 47 km clearance. Monterey to Point Reyes is 181 km straight, including 35 km inland.

A June 2014 satellite view shows the broad curve at Monterey and cloud near shore. It supplies visual context only. Position and crossing lengths come from the projected shoreline.

## Physics

The original pressure grid remains useful for sampling air. A wave traveling in water needs different geographic support. Neither coarse line resolves local water depth.

## Prediction

No prediction was scored here. The geometry was frozen before testing the offshore alternatives.

## Decision

Keep the original grid as an air reference and the two connected alternatives as separate geographic tests.

## Limitations

The clock is simulated. Historical CO-OPS observations may not reflect the data available then. Fourteen non-overlapping target windows capture few individual weather systems.

A globally generalized land mask cannot resolve the piers or inner coastline. The geographic audit is only for the offshore signal and coarse atmospheric forcing.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the original grid as an air reference and the two connected alternatives as separate geographic tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shelf-footprint-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shelf-footprint-20261229.json)
