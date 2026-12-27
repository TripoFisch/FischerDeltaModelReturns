# Does the public fish report use the same Sturgeon water as the Delta map?

Registered December 27, 2026 UTC on
93d1287a1ea43464a6ada6508c29091f4e0bf1c7 after the
[reporting audit](missing.md) identified that the public
`fishing.html` opens the Bay root current index, which names the
legacy DSM2 comparison as its default. This is a source selection
test, separate from missing-score handling.

Compare the existing report with the explicit `versions/ours/`
index and its own fishing payload for San Francisco Bay–Delta.
Verify cycle, reach fields, lengths and species support. Count the
differences on a common issue where possible, including any scored
target and protected records from unavailable temperature. Report
when no common issue can be verified. No contested forecast, held
reading or reality score here.

Use only the Sturgeon variant for the Bay report and retain the
ordinary current index for other regions. Require a matched issue
and region before showing species rows. No fallback to a comparison
if Sturgeon is missing. Exercise the normal and missing variant and
a mismatched cycle in two desktop browsers. Confirm unsupported days
and regions remain explicit. Do not change any published science,
map routes or competitor data. Retain a reader change only if these
tests and the cross-region checks pass.
