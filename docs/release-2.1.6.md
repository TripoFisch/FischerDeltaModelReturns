# Sturgeon 2.1.6 · Shorelines and forecast timing

30 December 2026 · [Open the map](https://tripofisch.com/sturgeon/bay-delta/) · [All nine regions](https://tripofisch.com/sturgeon/) · [Lab notebook](https://tripofisch.com/sturgeon/lab-notebook/)

## Where the dots can move

An edge shared by two pieces of the same waterway could stop a marker as if it had hit land. The viewer now joins verified water surfaces in the Bay–Delta, Columbia, New York Harbor and Rhine–Meuse. The pool outlines retain islands and separate bodies of water. The map checks the source geometry before applying a correction.

In [two replays across nine regions](https://tripofisch.com/sturgeon/lab-notebook/shoreline-pool-replay-20261230.html), each starting with 39,974 supported locations, the change restored 7,076 and 6,955 one-minute moves. Every restored step stayed in mapped water. These counts describe movement on the screen. They cannot tell us whether the current was the right speed. Another 4,052 Bay starting locations fell outside the water mask, mostly individual floodplain cells. A fixed shoreline cannot tell us exactly when a marsh flooded.

## Which forecast is current?

The river and offshore maps can update at different times. The runner checks ocean coordinates and required fields, retries incomplete inputs and tracks the oldest issue among the selected components. The viewer warns when the first offshore field is missing and shows the earlier time when it retains a previous one. The [first-publication check](https://tripofisch.com/sturgeon/lab-notebook/budget216-offshore-20261230.html) caught all eight synthetic outages, up from one. [Longer outages](https://tripofisch.com/sturgeon/lab-notebook/sea-refresh-outage-20261230.html) can still delay recovery.

Delta labels identify Sturgeon's temperature, sediment and salt calculations. Temperature and sediment remain experimental channel averages. The runner keeps the native time axis on short runs. For water use, [OpenET requests](https://tripofisch.com/sturgeon/lab-notebook/openet-wire-20261230.html) use the documented option names. The requested day, latest stored day and actual map period can differ. A corrected request cannot guarantee a new reading.

## What the measurements support

The [regional scorecards](https://tripofisch.com/sturgeon/scorecards/2.1.6.json) retain the previous station measurements and comparison periods. This patch establishes no new 14-day forecast win. Three research results explain why the default physics stayed put.

- [Delta salt](https://tripofisch.com/sturgeon/lab-notebook/salt-front-replay-20261230.html). A trial reduced 14-day conductivity error from 370.85 to 365.91 µS/cm in a replay. It lost too much accuracy early on five starts and slightly worsened Collinsville.
- [Sacramento River forks](https://tripofisch.com/sturgeon/lab-notebook/delta-shear-transfer-20261230.html). A momentum trial helped four of five gauges. At Sutter, its flow error was 37.088 m³/s against 33.223 m³/s for an earlier DSM2 replay, a loss of 3.865 m³/s. Both flow and conductivity figures use root mean square error. These replays cannot settle a contest between forecasts issued at the same time.
- [Floodplain storage](https://tripofisch.com/sturgeon/lab-notebook/storage-pool-transfer-20261230.html). A revised table cut average absolute volume error in one pool from 16,526 to 735 m³ against surveyed ground. The effect on peak level was under half a millimetre. The test still left 209 excess wet cells.

The [release check](https://tripofisch.com/sturgeon/lab-notebook/sturgeon-216-release-20261230.html) covers the historical evidence and package versions. Unfinished studies stay visible and carry no model decision. See [the previous release](release-2.1.5.md) and [open work](release-next.md).
