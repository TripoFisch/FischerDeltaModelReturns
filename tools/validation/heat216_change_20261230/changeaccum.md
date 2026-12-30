# Should a forecast cold or warm spell persist in the air trajectory?

Registered 2026-12-30T18:41:32.230012+00:00.

Does carrying a forecast temperature change from one day to the next avoid losing sustained heat events?

The previous daily-change driver added the forecast increment only to a repeated local cycle. It can give an unchanged warm day the same air as an unchanged cold day, even though they deliver different heat. Regional water change errors followed same-day air departures in the development panel.

Begin with the frozen day-change trajectory on the first day. On later days use the pre-issue seven-day mean local cycle plus the change in regional air since the same time yesterday, plus a fraction of yesterday's predicted departure from that mean cycle. The fraction is the lag-one coefficient of the seven prior observed daily means relative to the prior week, clipped to zero through one. Use zero on an exactly flat preceding week. Check alternatives retaining the full departure and using a three-day exponential memory. Confirm that zero retention restores the prior difference forecast. Use all frozen aircell runs, station coordinates and matched airport and marsh reporting times. Keep the original air, regional, daily-change and their equal two-weather air mean as controls. Check each existing point score, signed daily errors and exact pre-issue conditions before new results. Require lower mean daily signed-error RMS, lower equal-station full and later-week errors, improvement on five of seven launches and all single-launch omissions versus regional and equal air at both 15- and 30-minute tolerances. Inspect all four stations separately. Report failures. No live weather claim. Any water trial is a separately registered follow-up.

See [shared controls and decision criteria](design.md).
