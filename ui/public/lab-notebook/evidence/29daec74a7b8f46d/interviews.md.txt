# Hudson and Raritan fishing trips

Extension to the [source screen](protocol.md), December 27, 2026 UTC on
`2c413af12eb527d4f11546e4c291d5fca22b6455`, before opening trip or catch files.
The [NOAA dictionary](https://apps-st.fisheries.noaa.gov/st1/recreational/MRIP_Survey_Data/MRIP_Survey_Variables_CAL2026.xls)
includes area D for the Hudson and Raritan estuary and a trip
identifier containing an interview date. This makes a field test
possible at estuary scale. The identifier and any personal fields
must stay out of all outputs. No scoring in this screen.

Inspect 2000–25 public [NOAA interviews](https://apps-st.fisheries.noaa.gov/st1/recreational/MRIP_Survey_Data/CSV/).
Verify each source's URL, hash, year, wave and column layout. Use
only real interviews in NY and NJ, area D and inland, fixed shore
modes 1–5, hook and line, with striped bass as the first target.
Verify species identity against NOAA. A shore intercept is more
local than a boat trip. Neither identifies the exact fishing spot.

Require positive hours, no more than 24, a valid date matching the
file and hour of day sufficient for the reported duration to fit
before the interview on that date. Use only individual unshared
catches or no available catch, including reported releases. Exclude
imputed, grouped, ambiguous or inconsistent records, missing catch
detail for a declared landed catch and dummy interviews. Require
a catch record for any identified species or an explicit record
of no catch. Check reported harvest, observed harvest and releases
separately. If the table stores zero as missing, verify totals
before accepting a zero. Record exclusions in order. This estimates
what happened on the sampled trips only. Do not use the unweighted
sample to project totals or probabilities to the entire fleet.

Keep years before 2014 as inventory only given the survey changes.
Freeze 2014–2019 for development, 2020 as a disruption check only,
and 2021–25 for evaluation. Require the same event and positive
counts as the original protocol, at least five and three nonempty
years, and peak and off-peak coverage separately. Examine the narrow
question of any striped bass encountered on a completed individual
trip regardless of size. Do not claim adult migration or retained
catch from a release. Record support, not calendar accuracy.
If sufficient, register any evaluation and selection criteria
before comparing predictions. Keep all 2026 outcomes closed.
