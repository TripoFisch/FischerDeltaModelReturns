# Does each Delta version supply its own water to the export canals?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-canals-20261231.html) · Canal transport · 2026-12-31 · completed

Rebuilding the four export canals reproduced all original files from the reference Delta. Sturgeon’s own source produces different water chemistry, despite nearly identical pump flow.

## Question

Does using Sturgeon’s Delta output at the four intakes change canal water quality and travel time? Can the transfer use one source throughout without inventing intake history?

## Method

Use each exact archived Delta directory and its own entry and geometry in a new private temporary source. Call the unchanged canal publisher into a fresh empty directory for each. Never write into a source issue, reach, active publication or shared checkout. Compare matching-day files against the originally published canal payload. A reference rebuild must reproduce the original future arrays before attributing a change.

Compare each inlet on shared UTC knots over the 14 days strictly after 01:15 UTC. Check canal inflow against upstream published export. Compare Sturgeon against the archived version for flow, conductivity, salinity, temperature and suspended sediment along each canal. Keep missing variables explicit, including the Richardson indicator if absent.

Independently compute cumulative conveyed volume to each midpoint from the source quarter-hour pumping record and section areas. Mark samples with too little history before travel and report them separately from genuinely supported departures. Do not score a held initial concentration as measured prediction. Test whether a pool is used directly at a storage intake or neighbouring channels are averaged. Identify unsupported pool fields and donor assumptions.

Record geographic source IDs, export nodes, header clocks, raw payload hashes and counts. This verification is about provenance and transport closure. An adoption decision needs observed field comparisons, support for required travel history and an agreed policy for optional variables.

## Measured

Matched discharge and source consistency, current and proposed field availability, RMS and maximum differences on supported canal cells, and the number of requests reaching before the first known input.

## Results

Registered after confirming only that all 45 common forward canal files were byte-identical. No canal was regenerated before registration.

The reference reproduced all 45 forward date files. Only 15 of those 45 files matched after switching to the Sturgeon Delta. These were the hourly node files. The station transfer preserved each hourly intake within 0.005 m³/s encoding tolerance.

The conductivity RMS change was 21.73 µS/cm in the California Aqueduct, 20.50 in Delta-Mendota, 7.30 in Contra Costa and 0.18 in North Bay. Water temperature changed by 0.310, 0.306, 0.566 and 0.397 °C RMS. The Sturgeon input does not provide the stratification indicator used by the reference.

The shorter Sturgeon intake history was insufficient at 23 of 92,400 future canal samples, all on Contra Costa. All other midpoints had enough delivered volume.

## Physics

Imposed pumping volumes can match across solvers even when the water entering the pump differs. Canal flow is presently prescribed along a constant-area section. Water quality is taken from adjacent channels and delayed according to travel volume. If storage is involved, the pool’s own concentration can differ from neighbouring channel averages.

## Prediction

Rebuilding the canals with the reference Delta should reproduce the historical canal files. Rebuilding them with Sturgeon should preserve the flow prescription when the pumping inputs agree. Water quality can differ materially. A shorter upstream record may leave long-travel segments without defensible source history.

## Decision

Keep the two-source replay as the baseline. Build and test a version-specific canal transfer that preserves the reference, supplies the variant from its own exports, and marks unsupported initial concentrations unknown.

## Limitations

Isolated replays provide no future observations. Pump volumes, hydraulic travel approximations and donor mixing are distinct sources of error.

## Reproduction

Use the same privately retained issue as the native field experiment and publish code and aggregate receipts only.

Replay this archived issue using the study commands and a new private output. Keep the reference, alternate, and any scratch activation records separate.

## Record history

- 2026-12-31 · Registered the two-source private replay after the whole-watershed support audit identified identical published canal files.
- 2026-12-31 · Completed the isolated checks on the archived issue. No publication, prior score revision or forecast accuracy claim.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-canals-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-canals-20261231.json)
