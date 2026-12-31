# Where does the Cache Slough system store the tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ryer-storage-20261231.html) · Forecast scoring · 2026-12-31 · completed

Shag Slough and Liberty Cut end separately in the river model. A 3.74 km waterway joins them on the map, upstream of both published locations for the same gauge.

## Question

Does the native Ryer model connect the same upstream wetlands and branches as the physical channel network?

## Method

Trace the native directed channels, pool contact and tidal storage area against CDFW’s 2016 orthophoto, the Liberty Island circulation study, USGS station records, Lower Yolo construction and Lookout levee records.

Project the two Shag gauge positions onto the same axis independently. Check station identity, the distance to each contact and the footprint of existing surfaces before proposing any new water area.

## Measured

Projected source locations and widths in metres, native network adjacency, basin area and section area integrated along each centerline at fixed reference stages.

## Results

One reservoir connection serves Liberty Island. Its stage-dependent surface at mean tide covers 17.90 km². Neither of the two northern channel endpoints has a second channel attached.

The 2016 orthophoto shows a stair-step waterway about 55 to 65 m wide, running from 11.1% along Shag Slough to the head of Liberty Cut. The public gauge positions are 1,164 m apart, at 15.8% and 30.2% along Shag. Both are downstream of that northern waterway.

Lower Yolo restored tidal habitat north of the waterway by 2020. Lookout opened another nine levee cuts farther south in 2024. Neither project has its own labeled reservoir here.

## Physics

Several dated pathways can fill and drain between Shag Slough, the northern wetlands and Liberty Cut. Existing stage curves must be accounted for before adding new plan area.

## Prediction

No forecast or flow score was computed. A changed coordinate listing alone cannot establish when an instrument moved.

## Decision

Test the missing path and northern filling on both published placements. Keep the old geometry and independently test a redistribution of existing storage. Keep all hydraulic changes private.

## Limitations

Only static mapping and design information were used. Uncertain bathymetry, imagery alignment, growth of vegetation, construction and subsequent scour all affect exchange. Hydraulic data outside the six development periods remain sealed.

## Reproduction

Read sources.md for the authority, date and scope of each geometric estimate. Use the same modules and archived geometry as prospect-reference and prospect-survey.

Run liberty_frame.py FRAMES and connections.py ARCHIVE_BASE EXTRACT_ZIP FRAMES NEW_OUTPUT with the private baseline. Check the three summaries with verify_connections.py.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Test the missing path and northern filling on both published placements. Keep the old geometry and independently test a redistribution of existing storage. Keep all hydraulic changes private.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ryer-storage-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ryer-storage-20261231.json)
