# Can satellite passes confirm the new water paths at Prospect Island?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-satellite-20261231.html) · Forecast scoring · 2026-12-31 · completed

The northern interior at Prospect Island went from 2.7% visible water in the early scenes to 41% in October and 46% in early November. More land in the south became visibly wet too. Two river connections are plausible. The link between the two basins is still uncertain.

## Question

How much of the land behind the openings looked like open water, and was a continuous path visible?

## Method

Fix the interior and control areas, likely opening boxes and inclusion rules on a 2016 California orthophoto before examining the satellite catalog. Check all 22 distinct Sentinel-2 acquisitions in the six open development windows from August 19 through December 3. Exclude all other dates.

Use Copernicus scene labels at 20 m. Check the normalized green and near-infrared difference at 10 m with zero and 0.5 thresholds. Require adequate clear coverage and both river and field controls. Translate all footprints by one native pixel in each cardinal direction to test registration. Check paths through each box with side-sharing pixels, then also with diagonals.

## Measured

Visible open-water percentage and area of each fixed footprint, clear-pixel support, sensitivity to unknown pixels, registration and spectral method, and local optical continuity. Each image is a single pass.

## Results

Of 22 passes, 5 supported the northern area in August and September, 3 the southern area. Two passed both checks for October and two for November. None of the November 19 to December 3 scenes passed the river and field controls. The November figures therefore describe November 4 and 11 only.

The median percentage classified as water in the northern interior was 2.7%, 40.9% and 45.7% across the three periods. For the south the figures were 1.0%, 14.9% and 36.0%. October and November exceeded the earlier values under all four one-cell shifts and after assigning every unclear early pixel to water.

The green and near-infrared contrast above zero gave 2.9%, 29.2% and 29.7% in the north and 0.2%, 4.8% and 17.7% in the south. The stricter index gave a different ordering in the north, with 20.0% in October and 14.5% in November. The imagery supports a large change relative to summer. It cannot establish that northern water continued increasing through the autumn.

Both methods traced an optical path through each river opening box on October 15 and November 4 and 11. Only the scene labels gave an edge-connected path through the interior opening on November 11. The finer index needed a diagonal there. It resolved the narrow spur on November 4 while the coarser labels did not.

## Physics

A large increase in visible water behind the levees makes a static dry interior implausible throughout the autumn. Where the water came from and how freely it moved between the two compartments are still open questions.

## Prediction

These are independent satellite observations of the surface. They do not predict stage, salt, travel time or discharge.

## Decision

Keep reversible island storage in the experiments. Do not set an opening time, an area curve or a rate of exchange from these images.

## Limitations

The percentages apply only to two preselected interior footprints on the sampled dates. They omit the banks and much of the island. Emergent vegetation and surviving trees can hide shallow water. Dark soil or shadows can look like water. Adjacent pixels at an apparent inlet do not establish a submerged sill or a connection below vegetation.

These Copernicus Sentinel-2 observations are diagnostic. Tide and turbidity may differ from one pass to another. Three October dates passed the remote control test, but only two also had sufficient local coverage. No new hydraulic case, reserved start or evaluation outcome was used.

## Reproduction

Set PYTHONPATH to the experiment directory and the previous gate_check.py directory. Run test_surface.py. In a private FOLDER run catalog.py FOLDER earth and catalog.py FOLDER c1, then read_cogs.py FOLDER and surface.py FOLDER OUT. The Collection 1 results use NumPy, SciPy, Shapely and tifffile.

Run verify_surface.py on the checked-in summaries without private images. Verify the masks and catalog dates before comparing any new downloads. Source URLs, tile fragments and hashes are listed in receipts.json.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep reversible island storage in the experiments. Do not set an opening time, an area curve or a rate of exchange from these images.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-satellite-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-satellite-20261231.json)
