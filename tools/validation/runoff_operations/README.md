# Dry Creek's gauge also sees reservoir operations

**Meter-scope correction:** the [follow-up source audit](closure_sources/README.md)
distinguishes the total 36-inch main from net irrigation deliveries: the Resort
fish farm branches from that main and returns water to the creek. The original
scale results below remain unchanged, but their frozen meter-description
metadata must not be used as a complete operational ledger.

The soil/drainage experiment is not an isolated test of an unregulated basin.
The [district's operating report](https://ceqanet.lci.ca.gov/2025081052)
documents Lake Amador storage, Pardee imports, irrigation exports and releases
to Jackson Creek upstream of the Dry Creek gauge. Its hydrology appendix gives
a 58.4 square-mile dam basin: **17.94% of the modeled gauge catchment**.

Capacity is **27.14 million m³**. The range of the report's 2001–2024 monthly
mean storage is **10.12 million m³**. Its historical January downstream volume
is 5.77 million m³, versus 0.10 million m³ in November. These are modeled or
reconstructed historical-condition monthly means, with substitutions for
missing records (PDF page 102), not complete measured release totals, 2026
event observations or daily release schedules.
The directly retrieved [district update](https://www.jvid.org/water-supply-update)
reports 13,200 acre-feet on December 1, 2026; its unused capacity is 10.85
million m³. Search caches returned older dates, so the dated raw HTML and
retrieval receipt are retained. December's state cannot initialize November.

The weir already measures generator and cone-valve releases. Downstream creek
flow adds spillway and fish-farm returns; net irrigation deliveries are exports.
An upstream total-main reading can also include the returning Resort fish-farm
branch, so its meter scope must be known before subtracting it as an export.
Adding the generator/valve records to an available weir reading would count
the same water twice. Some historical meters begin only in 2015 or 2017.

## What the scale calculation establishes

These storage volumes are material relative to the previous January model's
8.17 million m³ covered-volume shortfall. They do **not** explain that shortfall:
an actual storage increase would reduce downstream water, whereas a release
would increase it. The necessary event-specific imports, exports and storage
changes have not been obtained. Historical averages cannot supply their signs
or timings in January or February 2026.

As an explicitly uniform-rain scenario, the previous November 18 Stage IV
rainfall corresponds to 10.01 million m³ over the dam's drainage area; January
corresponds to 12.18 million m³. These are precipitation volumes, not runoff or
inflow estimates. Spatial rainfall, infiltration, ET and operations remain
unresolved. A fitted downstream recession could mix groundwater behavior with
reservoir operations, diversions and channel losses.

Keep the new conservative drainage equations, but assess their water pathways
separately from total-gauge fit. Do not attribute all recovered January volume
to groundwater or tune a return time to an operating release. To close this
budget, obtain time-stamped lake storage, Pardee imports, irrigation-main flow,
weir or complete generator/valve records, spills and fish-farm returns, then
route the unregulated subcatchment plus the measured lake release. Also account
for downstream creek irrigation withdrawals and returns, channel exchange and
changes in channel storage: the report documents direct creek deliveries as
well as the irrigation-main export. Dam releases alone do not close the gauge
budget.

## Reproduction and source integrity

`evidence.json` contains the visually verified table values, exact PDF/HTML
hashes, acquisition dates, source URLs and PDF page locations. The source PDF
is the official California archive copy; the district's older PDF URL returned
404. January and February meeting pages offered agendas, not operational
series. The full source files are retained in the research artifact bundle;
the compact table preserves their numerical evidence in Git.

```sh
python tools/validation/runoff_operations/audit.py \
  tools/validation/runoff_operations/evidence.json \
  tools/validation/runoff_storage/results/inputs.json.gz NEW_RESULT.json
```

The committed result is a deterministic source/scale audit. It does not score
a new forecast or apply a fabricated reservoir correction to production.
