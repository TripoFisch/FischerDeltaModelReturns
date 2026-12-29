# Do other source records help explain the simultaneous June gaps?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-outage-20261229.html) · Quarter-hour water temperatures · 2026-12-29 · completed

No alternate temperature record supplied any of the 14 hourly timestamps missing at all nine gauges in June 2026.

## Question

Can an event feed restore directly measured hours when all nine hourly series stopped together?

## Method

Locate all June 2026 hours with nine simultaneous absences in the original archive. Check raw sentinels and absent rows separately at every gauge. Compare event availability and subhourly neighbors before and after each missing timestamp. Repeat for all shared and isolated omissions in the earlier two years. Test the nearest clock alternative without shifting any official value.

## Measured

Preserve the complete hourly comparison. Require unambiguous station, units, sample time and cross-feed agreement before treating a coincident event reading as direct support. No substitutions at unmeasured times. Report all lost sites, excluded cases, timing alternatives and shared outages. No operational change or scoring claim against an independently issued competitor.

## Results

Among 126 lost station readings, 104 had invalid entries and 22 had no matching row. No usable event record had valid readings at both adjacent quarter hours for those slots.

At other times in 2026, 21 isolated absences and one shared gap could be paired with actual event observations. All were at Robinson Riffle.

## Physics

Concurrent gaps across distant sites warrant an archive investigation. The repeating pattern does not identify why the readings were lost.

## Prediction

The shared outage cannot be filled with the four denser series used here.

## Decision

Preserve these gaps and distinguish missing reporting from measured temperature.

## Limitations

Use only previously studied late-May through July dates and public California Water Data records in 2023, 2024 and 2026. No 2025. The earlier hourly forecasts and gauge records are immutable. New subhourly comparisons are sensitivity checks with 2023 choice and separately sealed 2024 and 2026 checks. Both feeds can be derived from one sensor. Original publication times and fish presence are unknown.

These are overlapping retrospective forecasts with earlier water observations and weather inputs. The thermometer can miss short pulses or sample only one bank. Repeated publication of a reading cannot validate instrument accuracy.

## Reproduction

Use python -B verify_final.py public and follow reproduce.md to replay the archive. The source clarification is preserved in lineage.json alongside the original acquisition plan.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-outage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sensor-pulses-outage-20261229.json)
