# Does the next week of weather help through its daily mean or its daily swings?

Registered 2026-12-30T17:13:51.298390+00:00.

Can a forecast of the next week's average air temperature and wind help Delta water even if its hour-by-hour pattern is less dependable?

Surface heat exchange depends both on daily mean air and on its timing. A previous week of hourly conditions may preserve a local afternoon breeze or marine cooling that a coarse forecast misses. A wet channel mixes that energy over several days.

Keep the original first seven days of meteorology, water, initial heat and geometry fixed. Replay the entire solver. After seven days, test three separations of air temperature and wind. The main trial keeps each forecast day's mean but restores the previous week's hourly pattern. The opposite preserves forecast fluctuations about a previous-week mean. A third trial keeps only the forecast daily mean, with no subdaily air or wind variation. A day is 96 quarters from launch, truncated at the last supported quarter, with unsupported weather excluded from both pattern and mean. Add air departures. Scale nonnegative wind to the chosen mean, using flat wind if there is no variation. Use the weekly cloud cycle and cap the same dew cycle at air temperature. Compare second-week errors against full weather, repeating the last completed forecast day after seven days, the pre-issue cycle alone, and holding. Require mean and omission advantages, five starts and a majority of gauges beating all controls, and no regression in 24-hour changes. Report the full restored weather controls and heat closure. No new horizon or operational change.

See [shared controls and decision criteria](design.md).
