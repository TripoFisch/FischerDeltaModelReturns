# Can the fishing report distinguish missing water from a low score?

Registered December 27, 2026 UTC on revision
93d1287a1ea43464a6ada6508c29091f4e0bf1c7 after the
[Humboldt fish check](fish.md). In isolated controls an absent
thermometer produced no halibut habitat score, yet its separate feeding
advisory gave zero and described poor conditions. The public reading
page used blank cells. This study covers all nine published regions
and all configured species. The Rhine has no local fishing file.

## Freeze and compare

Capture the first available public current index and matching fishing
file for each region during this run. Verify the issue identity before
using a pair. Retry a mismatched or unavailable pair together. Keep
the originals unchanged, record times and hashes, count each target
species-day once and distinguish closed days, unsupported water, finite
zero and positive scores. Do not read any sealed observations or treat a
model output as a fish observation. This is a reporting test. No forecasts
are graded and no counts from different cycles imply skill.

Compare current code against returning a missing feeding score and an
explicit unavailable state on open days without a valid habitat estimate.
Show missing habitat, missing reaches, closed days, actual zeros and
out-of-calendar days distinctly. Explain regional limitations plainly,
preserve numeric ratings where supported and avoid extrapolating Bay
survey evidence to other regions or implying a catch probability.

For each configured target use every calendar month on the first of
the month in 2026, three habitats (missing, numeric zero, positive),
regular conditions and strongly turbid conditions. Keep every available
legal zone, protected rule, warning, supported calculation and closed
state exactly unchanged in the code comparison. Check the real public
payloads for how many cases the candidate would affect. Acceptance
requires a null score and unavailable state in *every* open missing
case, no other changes in the paired calculations, and no dependence on
a false zero for other consumers. Check the publisher and reading page
with isolated fixtures and replay the captured public records in both
desktop browsers. Keep all prior issued records unchanged. A passing
result supports a reporting correction only. No fishing regulation,
biology, ranking, catch claim or hazard calculation can change here.
