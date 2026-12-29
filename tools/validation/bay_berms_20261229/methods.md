# How we tested the shoreline handoff

## Water support and model ownership

The earlier [aerial comparison](../bay_rims_20261229/air.md) identified three discrepancies. We projected the 2021 SFBOFS static footprints, compiled Delta lines and historical DWR geographic centerlines to UTM zone 10N. The DWR input uses NAD83, so we explicitly transformed it to the common WGS84 coordinates. These are archived snapshots. A change in shoreline, a marsh below a canopy or a different survey datum can affect interpretation.

We matched original DWR channel identifiers and upstream and downstream junctions to the archived hydraulic inputs before interpreting the lines. Of 553 modeled elements, 551 hydraulic rows match. The two additional model elements, 902 and 903, remain in the audit but do not supply evidence for changing a route. A hydraulic channel can extend farther than its drawn survey or have additional lines to junctions. We keep the measured, rendered and hydraulic lengths separate.

* In the northern 3.42 km² patch, 14 mapped branches already belong to the network. They include connections near Montezuma Slough and the Roaring River intake. Do not flood that area a second time without reconciling its existing water.
* The southern 5.36 km² patch contains no Delta line. The [Alviso notes](gates.md) explain why an outlet test is needed.
* The third 2.12 km² discrepancy near Browns Island is outside the previous 60 m bed-grid survey. Its extent cannot be recovered from that survey. The [first overlay](region_inputs.py) stopped on the empty intersection. The [bounds check](grid_envelope.py) reports no support and preserves the usable cases.

The [active region file](../../../regions/sf-bay-delta/bay.toml) and serialized boundaries determine the interface. The configured eastern cut is near 121.79° W and the handoff near 121.802° W. A broad place name in a region description does not identify these edges.

## Where does a channel cross the mesh?

The [line audit](line_runs.py) intersects each projected segment with the Bay boundary, partitions the distance along the line and classifies each interval. The current split is compared with this geometry over mapped water. A missing interval lies outside the Bay and outside the part retained for network transport. An overlap lies inside both. The sum of correct and incorrect intervals must reproduce the entire length. We independently checked the source DWR axis, whose node connectors were never added, and synthetic contacts including tangency, multiple crossings and reversed orientation.

Counting every mathematical change of ownership gives zero geometric error by construction. It also creates unsupported physical mouths. Ignoring interior switches shorter than 60 m or with no mapped water eliminates many artifacts but still leaves 11 unsupported new returns on each grid and fails to preserve one old cut. Exact geometry alone is insufficient.

## Where does a returning parcel go?

The Bay correction uses each edge midpoint. The returning parcel uses its own contact point. For a point a + t(b − a) on an edge, the difference of squared distances to two possible return sites is linear in t. The [return audit](face_routes.py) clips that interval against all sites and checks it with a separate dense sample. A tie stays with the first contact.

The original grid has six edges split between different nearest return sites. Their disputed portions sum to 662 m out of 11,628 m of classified interface. Both 470 and 471 intersect a shared edge. About 71 m of that 199 m edge changes owner depending on the contact point. Allocating part of each edge to the relevant geometric crossing restores the 25 old contacts, yet leaves 585 m of disagreement. On the full and refined-shore grids the total falls from 400 and 367 m to about 320 m each. These are lengths rather than volumes. Only velocities could establish which parts see inflow.

## What counts as a safe passage?

The [candidate study](branch_views.py) screens all lines for exactly one supported outside interval between inside endpoints, no gate or pool endpoint, mapped-water and DWR overlap of at least 95%, mapped length of at least 60 m and the native axis within 120 m of both contacts. Every mesh must agree. New cuts use the runner's actual supplementary interface assignment. The [contact follow-up](repair_mouths.py) independently tests the physical edges and old return assignments along their full lengths. A nearest bank is insufficient if it is the opposite bank.

The [coordinate study](map_distance.py) compares direct DWR projection with distances after trimming synthetic junction links. The [water and mass check](port_balance.py) compares the same physical finite volumes with and without an inserted join. Positive parent flow heads downstream. Its upstream contribution to the Bay is negative, and the downstream contribution is positive. The two generally do not cancel if the intervening volume changes. We test seven synthetic discharge cases, both orientations and two time increments. The assay that omits one return must fail for each nonzero case.

The [Rust experiment](run_engine.py) isolates the network side. A private Cargo project compiles the local engine unchanged. Each synthetic test uses the projected physical distance, a uniform 10 m² area and either 0.5 m/s advection or test dispersion at slack. Both endpoint alternatives use interface-only elements on the Bay side and make no assertion about the storage assigned to these elements by a future hydraulic solver. The tests confirm where the engine needs a continuous waterway. [Results and limits](README.md) describe why this is still research.
