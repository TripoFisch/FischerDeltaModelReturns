# What happens to the water between the Bay and the channels?

Watching a map can miss a serious distinction. A channel may carry simulated flow even when the transport engine has no route there for a parcel. A visible pond can have several controlled outlets. In these tests we compare the actual mapped water, the surfaces used in the Bay, the length used for transport and the measured discharge of a real gate. All changes are confined to experiments.

## A passage along Chipps Island

Channel 442 follows **Spoonbill Slough** between Honker Bay and the Sacramento River. [California DWR's location map and description](https://water.ca.gov/-/media/DWR-Website/Web-Pages/Programs/Engineering-And-Construction/Files/Collaborative-Delivery-Program/CM-2022-1_ChippsIsland_RFQ.pdf#page=13) identify the eastern boundary of Chipps Island. [California's response map](https://nrm.dfg.ca.gov/FileHandler.ashx?DocumentID=16225#page=66) uses Spoonbill Creek. We match these locations by geography. The archived model element has a number.

The aerial shows a curving, continuously water-filled channel between a greener marsh to the southwest and embanked ponds to the northeast. Its northwestern end opens into the shallower bay and its southeastern end into the broader river. The overlay follows this passage. A straight line from each end to a network junction continues well beyond the surveyed centerline into open water. These observations apply to this historical mosaic only.

All 973 samples of the DWR centerline and all 1,018 samples of the original missing stretch passed a green versus near-infrared water screen at zero. The route was connected even without closing a single pixel gap. Away from mapped edges, about 99.7% of the jointly wet reference pixels passed the screen and 32.1% of the jointly dry pixels did too. Green water can resemble wet vegetation. The agreement of the two shorelines, source line, visual evidence and connected path is more useful than the index alone. See the [air-photo test](aircheck.json) and [flight and tile record](flight.json). The 3 m sample uses 2022 USDA National Agriculture Imagery Program photos distributed by California DFW. The intersecting source tiles include May 18, May 19 and September 8. A tile list does not identify the specific day for each pixel.

### Why this passage disappeared

The [current join](../../../python/fdmr_runner/handoff.py) gives the entire line to the Bay if both endpoints lie in the Bay mesh. Here a 3,055 m middle section leaves that mesh. The network still transports **water in its hydraulic calculation**. The ownership rule suppresses tracked material and displayed water there. Lengths below are model centerlines over mapped water. They do not measure lost water volume or predict salt accuracy.

| Bay mesh | Missing now | Duplicated now | Missing with three supported passages | Duplicated after |
|---|---:|---:|---:|---:|
| Original, 8,429 nodes | 5,596 m | 2,529 m | 1,786 m | 2,529 m |
| Full, 53,626 nodes | 5,230 m | 2,529 m | 1,513 m | 2,529 m |
| Refined shore, 13,998 nodes | 5,230 m | 3,086 m | 1,513 m | 3,086 m |

The [full interval audit](intervals.json) includes all 553 lines. The [geometry experiment](bridge.json) removes about 68% of missing length on the original grid and 71% on the other grids. Restoring 442, 464 and 528 requires an exact intersection at each end. Sampling near each intersection adds a few metres of unintended overlap. All three have reciprocal faces on the three grids for three different internal split locations. Existing junctions and the ordered 25 ordinary cuts remain unchanged. We retained the old return assignments on existing edges.

Two more plausible openings on 463 and 543 lack reliable reciprocal support. We [checked every nonempty subset](launch.json) of the five candidates. Moving the launch a metre inside the wet mesh along each channel supports the same three paths. Moving it to each contacted edge's midpoint supports no accepted subset under the 25 m movement limit and other guards. Forcing the physical face alone does not fix a nearest-contact return disagreement. A shared opening needs its own test on the Bay side.

### The map has its own length

The DWR line on 442 spans 2,918 m and the hydraulic input says 2,918.46 m. With added links to junctions, the compiled map line is 4,617 m long. Applying the displayed fraction inside the gap directly to transport would keep only 1,931 m of the hydraulic length. Projecting onto the original DWR axis or removing the extra endpoint segments independently recovers all 2,918 m. At an illustrative steady 0.5 m/s, this is 97 minutes instead of 64. No current measurement was used in that illustration. See [all coordinate checks](chainage.json).

### A geometry fix that failed in the engine

Splitting each passage at a neutral point permits one cut on each child segment. This is compatible with the existing [cut interface](../../../crates/fdmr-compute/src/network/joins.rs). Our [explicit water and dye test](balance.json) found at most 9.51 × 10⁻¹³ relative residual under synthetic forcing. The field writer rounds measurements to single precision. With a gradient it can change signed net exchange by about 5.2 × 10⁻⁸ m³/s in these small synthetic tests. Keeping the original parent field and evaluating the neutral point in double precision on read reproduces the rounded parent to within floating point roundoff.

That was insufficient. We ran the actual Rust [NetworkTracer](../../../crates/fdmr-compute/src/network/mod.rs) in a private build on all three retained physical passage lengths.

| Representation | Correct travel cases out of 72 | Share past the middle after ten minutes at slack |
|---|---:|---:|
| Two cuts written on the same original element | 36 | Untested |
| Artificial junction between two children | 72 | 0% |
| Single continuous branch with Bay handoff junctions at its ends | 72 | 47.4% |
| Single continuous branch with separate cut elements at its ends | 72 | 47.4% |
| Continuous control with no handoff | Untested | 47.4% |

At slack we placed 4,096 dissolved parcels 3 m before the proposed internal join, with a test dispersion of 2 m²/s. The averaging is over three lengths, three locations and three random seeds. The [routing code](../../../crates/fdmr-compute/src/network/routing.rs) deliberately reflects random motion at junctions. Introducing a new junction inside continuous water created an artificial barrier. Both endpoint alternatives kept exactly the unsplit penetration counts in every case. Read the [native-engine results](tracker.json) and [source](track.rs).

**Keep a continuous physical branch.** The evidence supports the two external interfaces as research candidates. These tests do not wire them into current data, biological exposure, backtracking, the Bay-side engine or the browser. Do not insert an interior node on this evidence.

## Other wetlands and measured devices

The [mapped-area audit](ownership.json) starts from three [independent shoreline disagreements](../bay_rims_20261229/air.md). A portion of the Montezuma area already belongs to the Delta network. The 5.36 km² South Bay patch has no corresponding network channel. The Alviso A8 complex has controlled connections. A separate historical A3W survey reports discharge through flap gates. We use it to test equations for this type of device only. See [agency and device tests](gates.md), [face and interval methods](methods.md), [the reproduction guide](reproduce.md) and [checks](checks.txt).

This is Sturgeon 2.1.3 research from 29 December 2026. No model, operational input or release was changed.
