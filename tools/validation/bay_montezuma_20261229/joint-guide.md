# Compare gate operations, marsh area and channel curvature

Follow [the original operating audit](gate-audit-plan.md), [pressure
controls](pressure-guide.md), [time verification](recheck-guide.md)
and [Rio Vista study](temperature-gates-plan.md) first. These
experiments leave the protected period sealed. None updates a deployed
setting or changes a forecast already issued.

The two questions have separate frozen plans. One compares turning
laws alone. The other combines the **original** bend-law experiment
with independently motivated changes to control timing and tidal area.
The latter includes retrospective DWR operating events unavailable at
the issue date. The newer 45 m footprint has its own independent test.
No result here uses readings at Sunrise or Cygnus.

## Order and reuse

Use the same six-case environment, cold-start cache integrity checks,
research workspace and previous operating references. All dates use
the fixed-offset CDEC convention verified against the agency reports.
Preserve both the raw gate workbook and its uncertainty. The combined
schedule uses fixed PST. Original seasonal, failure and daylight-aware
tests remain separate. A permitted schedule, a daily temperature
proxy and a logged event answer different questions.

```sh
python -Bu turning_costs.py
python -Bu combination_cases.py declare
for c in aug19 sep03 oct03 oct18 nov02 nov19
do
    python -Bu combination_cases.py "$c" spread sharp spatial steep
done
python -Bu combination_scores.py turning
for c in aug19 nov02
do
    python -Bu combination_cases.py "$c" turnledger landledger fullledger fullland
done
python -Bu combination_cases.py oct03 fullledger
python -Bu combination_cases.py sep03 turnledger turnsummer landledger fullledger fullland
for c in oct18 nov19
do
    python -Bu combination_cases.py "$c" turnledger turnreport landledger fullledger fullland
done
python -Bu combination_scores.py coupled
```

All physical simulations are independent after the input table is
verified. Only independent slots are run concurrently. Reuse requires
an exact match of all three post-issue control inputs, channel drag
and floodplain selection. The original model, original bend and
original rim are available on all dates. For example, when October 3
has no gate-input correction, the logged combination with the original
bend is identical to the previously tested bend. The year-round closure
sensitivity creates no additional unique trajectory. It reuses
the November 2 bend plus ledger trajectory on the one affected date
and the unmodified bend otherwise. A failed process is repeated only
when it has no completed receipt. The input matrix lists each assignment.

## Reading the results

- **spread** shares signed turning between neighboring intervals.
  **sharp** retains losses only for width-scale turns above 0.5 radians.
  **spatial** and **steep** average each law over four longitudinal
  sampling origins. A credible proposal must pass both the first
  and corresponding averaged placement.
- **turnledger**, **landledger** and **fullledger** pair the logged
  seasonal setting with bends, the original restored ground, or both.
  **fullland** omits the gate correction. **turnsummer** uses only the
  eligible temperature history and preserves the reported autumn
  regime across the unsupported all-shut interval. **turnreport**
  follows the same temperature procedure then holds the reported
  autumn regime. **closure** isolates the all-shut interval.
- The **pressure** files contain measured flow error in m³/s,
  relative tide error in minutes, signed exchanges, water checks and
  the per-date transfer receipts. The **physical** files contain
  equal-date averages. **Both wins** counts dates where pressure and
  flow improved together. No direct inference of a correct bed or
  gate opening follows from a speed or timing improvement.
- The **regional** and **checks** files use the frozen masks and seven
  bands. The original unmodified case is **prior** in salinity tables
  and **base** in pressure tables. Report the number beating the last
  reading over supported pairs. The **competitor** file compares paired
  historical DSM2 QUAL EC only. The **differences** file reports the
  joint minus each named baseline in the original units.
- Additional Beldon and recovered November readings are checked only
  after verifying and recording prediction and monitor hashes. These
  readings cannot change the original decision. Earlier studies used
  an incorrect provisional flow time convention. The **mode** discharge
  here comes from the corrected clock verdicts. Its paired conductivity
  scores and original gate assignments remain unchanged.
