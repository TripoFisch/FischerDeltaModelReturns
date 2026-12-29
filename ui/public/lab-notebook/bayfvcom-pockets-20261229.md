# What happened to the last missed patch of native water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bayfvcom-pockets-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Denser triangles improved the overall footprint but newly covered an excluded island centre. None of the five grids met all geometry rules.

## Question

The package retains narrow waterways but a comparison with the 2021 source still flags one connected omission over five hectares. Does it break a real hydraulic path, and can it be kept without adding shortcuts?

## Method

Use only the existing static survey and map. Recreate retained and skipped triangles with the package locator. Compare its interior classifications against the independent Matplotlib triangle finder. Audit graph components connected by positive-length edges separately from components touching at a single point. Map centroids and include the largest misses and any restored gauge. Record area, width and extent, reported handoff, incident open edges, nearest gauge and whether each component is reachable along a chain of fine triangle edges from the main body.

Keep the active mesh and unrepaired comparison unchanged. For a conventional alternative retain the existing five-hectare threshold but allow up to twice the original number of repair rounds. Independently halve the nominal spacing factor, keeping the original minimum and maximum spacing, land mask, rounds and repair threshold. Finally try a topology-led repair by preserving original nodes one shared-edge ring beyond each missed component of at least five hectares plus the nodes of the component itself. Use the same island and thinning rules and count added nodes, triangle centres outside the original support and handoff changes. No addition spanning separated islands is acceptable as a fix.

Compare the survey triangle footprints using exact planar union and set difference if the supplied topology allows it. Distinguish those results from sums of triangle areas classified by centroids alone. Preserve a complete area ledger including spurious gains and recorded failures. If a polygon operation is invalid keep the incidence and centroid results and report the failure rather than repairing the input geometry.

## Measured

Keep a geometry candidate only if one finite-edge component connects every registered station, ocean and Delta handoff, no reachable miss of five hectares remains, no newly occupied island centre or branch disconnection is introduced and total nominal volume is within one percent of the retained fine survey. Require less than one percent additional area relative to that survey and no increase in excess area over active. Record geometry cost and all failed criteria. Improving geometry alone does not authorize a change to the Bay pressure or forecast experiment.

## Results

The current coarse grid omits 7.05 km² and adds 7.76 km² relative to the fine retained geometry. Two independent centre tests disagreed at IDs 42097 and 84542. The largest grouped 6.81 ha omission contains only four triangles outside the main shared-edge component.

A denser treatment cut missing area to 1.38 km² and additions to 2.36 km². It included previously excluded triangle centre 100658. Repeating the narrow repair or adding a local ring also failed.

## Physics

A point contact cannot support a finite face flux. The apparent loss of one large patch cannot be fixed merely by filling the coarse grid. Fine boundaries and the island cut both matter.

## Prediction

No stage or current claim from changes to the shoreline footprint.

## Decision

Reject the tested grid replacements. Preserve the unresolved overlap and examine a boundary-constrained coarsening independently.

## Limitations

A mapped discrepancy can reflect a shoreline date, survey support or linear interpolation at an island. A point contact cannot carry a finite face flux, whereas a shared-node pressure equation can sometimes transmit across it.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the tested grid replacements. Preserve the unresolved overlap and examine a boundary-constrained coarsening independently.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bayfvcom-pockets-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bayfvcom-pockets-20261229.json)
