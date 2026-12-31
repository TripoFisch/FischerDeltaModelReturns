# Does stored forebay water better explain measured conductivity and temperature at Banks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-pump-measurements-20261231.html) · Canal transport · 2026-12-31 · completed

The legacy Banks sensor HRO returned only missing data. At Jones, water supplied by Sturgeon was closer on temperature and farther away on conductance than the DSM2-fed reconstruction.

## Question

At Banks can a parcel drawn from the resolved forebay reproduce measured conductance and water temperature more closely than the connected channels? How well do the two Delta versions supply Jones?

## Method

Use hourly electrical conductance and water temperature from DWR CDEC HRO and TRP, sensors 100 and 146 in reported units. Retrieve only historical dates and compare exact UTC hours from 24 December 16 UTC to 31 December 00 UTC inclusive, ending before the Delta issue. CDEC times use Pacific standard time. Keep source URLs, hashes, flags and acquisition times. Reject missing, invalid, conflicting or flagged readings. Inspect any excluded counts and report a sensitivity to isolated jumps, without revising accepted values.

Use published station coordinates and project onto the declared intake route only. Require a distance no larger than 500 m. The closest modeled segment is primary. Also check the adjacent plausible segment where both are within 500 m of the instrument. Respect travel time to each segment’s midpoint. Exclude any source with insufficient delivered water. Compare at strictly identical times and keep the number of usable pairs and time support for every source visible.

Compare the original canal version, the Sturgeon connected-channel donor and an independent alternative using Sturgeon’s exported storage-pool state where available. Hold flow and geometry fixed for the latter pair and check transit sign, concentration support, conversion units and alignment. No mixture is adjusted to fit the data. Jones has no corresponding pool and is a comparison of the first two branches only.

Report RMSE, signed bias and median absolute error, separately for each site and quantity. Inspect day-sized blocks of 24 hours from the common clock and flag the short last block. Require a minimum of four blocks with at least 18 paired hours each and lower aggregate RMS and absolute bias on both quantities, with lower daily RMS on a majority of supported blocks, before suggesting an independently repeated trial. Check both admissible Banks segments. This historical diagnostic cannot promote a new donor rule by itself.

## Measured

Matched historical errors, usable and rejected observations, sensor location, geometry and parcel travel support. Maintain separate hypotheses for physical provenance and measured skill.

## Results

Registered after consulting the station catalog and map distances and before collecting or inspecting measured conductance or temperature. This study uses no observation after the 00:15 UTC Delta issue.

All 153 HRO values per sensor were missing. Jones TRP supplied 152 usable pairs per variable. Sturgeon channels against DSM2-fed canal water had RMS errors of 144.01 against 140.97 µS/cm and 1.155 against 1.646 °C. The temperature gain covered five of six qualifying daily blocks. Conductance did not improve in any block.

## Physics

The forebay stores, mixes and releases water to the aqueduct. Its concentration can differ from incoming channels. The recorded instrument sits several kilometres down the pumping route, so both hypotheses must include transit through the actual intake geometry before comparison.

## Prediction

A stored donor should alter a pulse’s timing and amplitude at Banks. If the connection represents intake water more faithfully, both conductivity and temperature errors should fall on shared valid hours, without just improving a single day. A mixed outcome requires retaining the separate alternatives for further tests.

## Decision

Keep HRO unscored. Register a different verified station at Banks as its own experiment. Treat follow-up work at Jones as exploratory.

## Limitations

A cycle’s reconstructed past can already include other contemporary observations and model adjustments. Named pump flows are input data. Exclude them from any skill comparison. The sensor depths and exact within-channel position are uncertain.

## Reproduction

Use the same privately retained issue as the native field experiment and publish code and aggregate receipts only.

Use the archived 01:15 UTC regional cycle and station receipts. Follow the commands in tools/validation/canal_pump_views_20261231/README.md. Verify the sealed vectors before scoring.

## Record history

- 2026-12-31 · Recorded both stations, pre-issue hours, branches, travel rules and comparison criteria before observing this window.
- 2026-12-31 · Retained the original HRO result after confirming the second Banks station in DWR’s monitoring inventory.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-pump-measurements-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-pump-measurements-20261231.json)
