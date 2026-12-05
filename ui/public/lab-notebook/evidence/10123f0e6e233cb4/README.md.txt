# Event operations: the accounting is explicit, the measured budget remains open

The December 4 follow-up sought event-specific Lake Amador storage, releases,
Pardee imports, irrigation deliveries and returns for the existing January,
February and November runoff comparisons. No complete operational time series
was obtained. The new [conservative ledger](../../runoff_closure/README.md)
therefore preserves missing external transfers and storage changes as unknown;
it does not fit them to the Dry Creek outlet residual.

## Correction to the earlier meter interpretation

The [2025 district report](https://ceqanet.lci.ca.gov/2025081052), PDF page 16,
states that the Lake Amador Resort fish farm draws from the 36-inch main and
returns water to the creek. A total-main meter upstream of that branch is not
the same quantity as net irrigation deliveries downstream of it. The report's
hydrology appendix, PDF page 102, describes **irrigation deliveries** as leaving
the creek system and adds fish-farm returns separately. Actual meter locations
and the provider's published-series definitions must distinguish these scopes.

The earlier audit's blanket description of the 36-inch main as an export was
too broad. Its historical scale calculations and prior model scores are
unchanged; no measured main-line flow was used in those forecasts. The frozen
`../evidence.json` and `../results.json` retain that earlier description for
provenance. Use the correction here before operational reuse.

```mermaid
flowchart LR
  P[Pardee source] -->|Lake import only| L[Lake Amador]
  P -->|Separate supply| K[Kreth / domestic system]
  U[Jackson Creek inflow] --> L
  L -->|Weir: generators + cone valve| C[Downstream creek]
  L -->|Spillway| C
  L -->|Total 36-inch main| M[Main-line junction]
  M -->|Net irrigation delivery| I[Irrigation]
  M --> R[Resort fish farm]
  R -->|Return| C
  L --> F[Caviar fish farm]
  F -->|Return| C
  C -->|Creek withdrawals| I
  I -.->|Unmeasured returns| C
  C --> G[Dry Creek gauge]
```

This diagram identifies distinct transfers; it is not a complete map of all
laterals or a measured 2026 flow record. Reservoir rainfall, evaporation,
seepage, changes in lake/main/farm/channel storage, unregulated watershed
runoff and drainage exchange are additional budget terms. The emergency
lake-to-Kreth pump is another possible export, not a routine assumed flow.
Internal transfers cancel when the enclosing control volume includes both
their source and destination, even if their amounts remain unknown.
The expanded ledger encloses the water-delivery network, not all land in the
watershed. Irrigation water leaves that network; it may remain within the
geographic catchment as soil water, groundwater or crop consumption. Returns
cross back into the network and require separate observations.

Do not add generators and cone-valve flow to a measured weir total. Do not add
the Resort branch as a second reservoir withdrawal when a total-main meter
already includes it. Do not add fish return as new external water to a budget
that already includes the farm. Direct creek irrigation withdrawals also need
their own return and consumption accounting.

The same report describes fish-farm operating ranges and irrigation seasons,
but they are not event measurements or guaranteed bounds. Its S014122
diversion estimate was capped and normalized because reported annual values
overlapped other diversions. It cannot be inserted as another measured loss.
Nor can total Pardee diversion or domestic demand automatically be called a
Lake Amador import: the Kreth supply branches separately (PDF page 17).

## What was checked

Exact response bytes and retrieval receipts are retained in the source bundle;
`availability.json` records the scope and remaining gaps.

- The newly retrieved district water page gives 13,327 acre-feet of storage,
  elevation 442.0 feet and 5.74 inches of seasonal office precipitation as of
  December 3, 2026. The earlier audit retained a separate December 1 snapshot.
  Neither supplies exact-hour event endpoint storage or a release hydrograph.
- All 12 attachments linked by the current 2026 board-meeting index were
  obtained and inspected. Ten return agendas/cancellation PDFs directly.
  January and February first redirect to archived-document HTML, which also
  provides direct public PDF links. Those links were followed: January is a
  one-page agenda and February a two-page agenda. Both list a monthly water
  supply report as an agenda item but do not include its data. No form or
  personal information was submitted. None of these 12 files supplies an
  operational time series.
- The 2024 and 2025 meeting-index filters returned no meeting attachments.
  This does not establish that the district has no records.
- The official state water-use dataset metadata, retrieved December 4, states
  temporal coverage through June 2025 and lists annual resources through 2024.
  Its November 2026 metadata-update date does not mean the values cover 2026.
- Two successful queries against the state's public Simple Version datastore
  found records ending in 2024 for all four district rights (A005648B, A012342A,
  A017605 and S014122), and no rows for those rights with `YEAR >= 2025`.
  This establishes the coverage of that dataset, not the absence of newer
  records held by the district or available elsewhere in CalWATRS.
- The state reporting page lists an October–September reporting year and a
  January 31 deadline. Applying that schedule gives January 31, 2027 for water
  year 2026; this date is a calendar inference. Some reports may already have
  been filed; that was not verified.
  The dynamic CalWATRS portal did not expose records to the web reader, and
  interactive browser access was unavailable in this chat. No claim of an
  exhaustive CalWATRS search is made.

The missing data prevent measured event closure. A smaller modeled residual
would not resolve that identification problem. The [prepared data request](DATA_REQUEST.md)
names the needed series and meter definitions; it has not been sent.

Primary public entry points: [district water supply](https://www.jvid.org/water-supply-update),
[board index](https://www.jvid.org/board-meetings),
[state dataset metadata](https://data.ca.gov/api/3/action/package_show?id=california-water-rights-water-use-reported),
and [state reporting guidance](https://www.waterboards.ca.gov/waterrights/water_issues/programs/water_diversion_reporting/).
The exact query URLs, responses and hashes are recorded in `availability.json`
and the retained source bundle.
