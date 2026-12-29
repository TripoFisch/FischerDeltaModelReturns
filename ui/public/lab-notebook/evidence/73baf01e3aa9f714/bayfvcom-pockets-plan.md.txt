# What happened to the last missed patch of native water?

The package retains narrow waterways but a comparison with the 2021 source still flags one connected omission over five hectares. Does it break a real hydraulic path, and can it be kept without adding shortcuts?

## Design

Use only the existing static survey and map. Recreate retained and skipped triangles with the package locator. Compare its interior classifications against the independent Matplotlib triangle finder. Audit graph components connected by positive-length edges separately from components touching at a single point. Map centroids and include the largest misses and any restored gauge. Record area, width and extent, reported handoff, incident open edges, nearest gauge and whether each component is reachable along a chain of fine triangle edges from the main body.

Keep the active mesh and unrepaired comparison unchanged. For a conventional alternative retain the existing five-hectare threshold but allow up to twice the original number of repair rounds. Independently halve the nominal spacing factor, keeping the original minimum and maximum spacing, land mask, rounds and repair threshold. Finally try a topology-led repair by preserving original nodes one shared-edge ring beyond each missed component of at least five hectares plus the nodes of the component itself. Use the same island and thinning rules and count added nodes, triangle centres outside the original support and handoff changes. No addition spanning separated islands is acceptable as a fix.

Compare the survey triangle footprints using exact planar union and set difference if the supplied topology allows it. Distinguish those results from sums of triangle areas classified by centroids alone. Preserve a complete area ledger including spurious gains and recorded failures. If a polygon operation is invalid keep the incidence and centroid results and report the failure rather than repairing the input geometry.

## Evidence and decision

Keep a geometry candidate only if one finite-edge component connects every registered station, ocean and Delta handoff, no reachable miss of five hectares remains, no newly occupied island centre or branch disconnection is introduced and total nominal volume is within one percent of the retained fine survey. Require less than one percent additional area relative to that survey and no increase in excess area over active. Record geometry cost and all failed criteria. Improving geometry alone does not authorize a change to the Bay pressure or forecast experiment.

## Calendar and protection

Offline, research-only evaluation of Sturgeon's San Francisco Bay geometry and current correction. Keep the existing Bay forecast, production region files and previous research unchanged. Reuse the NOAA NCEI January 2021 public catalogue recovered in the Bay shelf experiment. Allow bounded, verified public DAP requests for one 5 January 2021 09 UTC spatial forecast file and its metadata. Total response allowance 12,000,000 bytes, including failed or partial requests at their reserved sizes. No hydrodynamic variables or observation targets, salinity, temperature, moving water levels, annual windows, protected data or 2025 resources may be queried in the mesh acquisition. Run all hydraulic calculations only on the designated compute guest. No deployment.

## Limits

A mapped discrepancy can reflect a shoreline date, survey support or linear interpolation at an island. A point contact cannot carry a finite face flux, whereas a shared-node pressure equation can sometimes transmit across it.
