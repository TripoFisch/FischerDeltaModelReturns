# Temperature-triggered operation on the 2026 studies

Run after the [clock and gate checks](recheck-guide.md), the
[public temperature study](rio-temperature.md) and the Beldon check.
Keep the previous solver settings and frozen starts. Use the existing
native hydraulic and tracer executables and the same paths as those studies.

```sh
python -Bu season_cases.py identify
python -Bu season_cases.py sep03 summer stay seen
python -Bu season_cases.py oct18 reported
python -Bu season_cases.py nov19 reported
python -Bu season_cases.py score
python -Bu additional_checks.py season
```

The [declaration](season-identities.json) records the earlier trial
when all three five-minute control vectors agree. For August every summer
arm is identical to the tidal regime at two-thirds opening from the
earlier measured-gates study. The archived schedule is the original
control. On the September 3 issue the trend puts the release at midnight
on September 7, the observed daily trigger at midnight on September 8,
and holding the last temperature keeps the one-way regime.
September 8 is also when the operator reported the change. The actual
hour and the daily trigger are distinct assumptions. The test assumes
reports arrive in time to supply the initial state. The release rule represents an interpretation of the permit. The
operator’s actual reasons remain unknown.

The autumn archive stays unchanged for summer, stay and seen. The
**reported** experiment holds the most recent issued regime in autumn.
The **shutdown** experiment overrides only all-shut autumn settings
unconfirmed at issue. It needs the complete original autumn schedule in
advance. It is a historical sensitivity. The temperature rule applies
only to the 2026 provision. These simulated dates also use reconstructed
boundary conditions. Do not read the results as scores for issued forecasts.

[Original scores](season-regional.json) use the unchanged 43-site
support and gauge mapping. The six-date mean uses an equal weight for
each supported station-start. A repeated gate sequence contributes a
tie where the model result is identical. An unchanged archive cannot
demonstrate a new advantage against DSM2 on a date where the summer rule
was inactive. Individual quality safeguards remain in effect.

The supplementary check verifies every trajectory and monitor checksum
before scoring. Beldon Landing uses sensor 324, event duration.
The November 19 additions follow the original data, then December 4
archive, then new service priority. All five sites, even ones without
new observations, have separate original, additional and combined
scores with a 24-reading minimum. They do not alter the main verdict.
