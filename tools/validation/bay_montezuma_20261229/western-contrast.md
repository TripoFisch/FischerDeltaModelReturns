# Salt separation in two western marsh sloughs

The comparison uses the [original positions](western-gauges.md)
of Sunrise Club on Chadbourne Slough (SNC) and Cygnus on Cordelia
Slough (CYG). Their conductivity difference is Cygnus minus Sunrise.
CDEC 100 is the same measure at both. Both 2026 records were
unseen until the earlier blind test. Here they are development data.

## Physical sites and links

The [2022 California aerial view](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-122.130,38.115,-122.015,38.208&bboxSR=4326&imageSR=3857&size=1460,1500&format=jpg&f=image)
shows a mix of winding channels and straight banks, interior ponds,
several close approaches, a north–south raised embankment and two
larger meandering sloughs on the east. The retained model reaches
follow the channels at this scale. [Pixel positions](western-routes.json)
are projected independently from the aligned network. The coordinates
are relative to the upper left of that request, with y increasing down.

- Reach 476 follows straight banks to junction 390 near (595,395).
  It can reach the open slough on the east through 477 and 478. A
  second arm winds southwest on 479. Its path follows the edges of a
  patchwork of enclosed water and land.
- From junction 391 near (331,634) to 382 near (362,801), the network
  permits parallel paths through 480 on the east and 481 plus 469 on
  the west. The two project around opposite sides of a complex marsh
  parcel. They rejoin toward 474 beside the Cygnus gauge.
- The shortest two modeled paths between gauges are 8.07 and 8.51 km.
  The next two are 13.40 and 14.66 km. These paths describe static
  geometry. Their ordering cannot quantify how much reaches either
  station. Narrow road crossings, submerged controls and exchange through
  the banks cannot be diagnosed reliably at this scale.

## Controls and water sources

[DWR's 2024 environmental report, chapter 2](https://water.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Endangered-Species-Protection/2024-FEIR-Long-Term-Ops/Chapters/02_FEIR_Project-Description_508.pdf#page=8)
describes the Morrow Island intake, its return routes and the Goodyear
Slough outfall. The [older federal operations description](https://www.waterboards.ca.gov/bay_delta/wq_control_plans/2006wqcp/exhibits/append2/doi/doi-10.pdf#page=113)
also documents the four Goodyear pipes and their one-way flap gates.
The archive has a four-pipe Goodyear gate and three pipes at the Morrow
intake. Mean HYDRO discharge at the Goodyear face was 52.6–58.2 ft³/s
outward. At the Morrow intake it was 43.5–47.6 ft³/s inward. The
calculated gate-face signs never reversed. The modeled flow at Cygnus did.
There is no independent operating log or measured flow for these four
western controls in this study. The model and the published design
agree on permitted direction. Actual operation could differ.

The [adopted Fairfield–Suisun order, page 1](https://www.waterboards.ca.gov/sanfranciscobay/board_decisions/adopted_orders/2025/R2-2025-0028.pdf#page=1)
sets out locations and receiving waters from 1 February 2026. The
[fact sheet](https://www.waterboards.ca.gov/sanfranciscobay/board_decisions/adopted_orders/2025/R2-2025-0028.pdf#page=66)
identifies Boynton Slough as the main receiving channel and records a
historical dry-weather plant treatment average of 12.8 million gallons
per day during 2020–24. Neither the plant average nor the 23.7 million
gallon permitted rate gives the discharge from a particular outlet
during any 2026 run. Duck ponds, a creek and multiple Boynton outlets
share the permit.

The 001 Boynton coordinates project about 44 m from mapped channel 484.
Neither the other Boynton outlet nor the licensed ponds can simply
be snapped to the same point. In the 53-channel neighborhood, all 86
external flow columns are designated agricultural diversion or drainage.
No separate inflow carries that plant name. Plant water could enter an
aggregated input. Adding a freshwater term without reconciling those
inputs could count it twice and worsen the common fresh bias.

## Repeat the diagnostic

Use the [sealed-run evidence](western-guide.md) without altering
its masks. In retrieval scratch run `western_air.py` once for
the regional photo. Offline, run `western_network.py`,
`western_routes.py` and `western_contrast.py`. The network script
uses the six paired 2026 HYDRO records. Only the named gated faces
extend the selected window. The stored local external values are the
series as used at the nodes, in ft³/s. The geographic comparison uses
the native model-coordinate lengths. The static paths allow either
direction and omit repeated nodes and routes above 15 km. Sum of
absolute flow, signed mean and time spent flowing are distinct metrics.

The contrast calculation fits a mean, linear trend and 12.4206012-hour
tide to paired observations. The amplitude is for the difference between
the two simultaneous sites. The 25-hour decomposition uses disjoint
groups from the issue time with at least 90 paired readings and a
separate sum of squares for the mean and departures within each group.
All action thresholds refer to the original quarter-hour mask.
The hourly, basic, adverse ±3%, alternate coordinates and omitted
November 2 tests are additional sensitivities.
