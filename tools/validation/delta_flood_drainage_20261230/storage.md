# Transfer a volume budget across winters

Use the earlier [instrument test](drainage.md) only. No new gauge, satellite
or operational record. The same-day rating was better than the decayed
maximum. Test whether a volume-conserving reach response changes this.

Daily inflow is the measured daily throughput at USGS 11453000, repeated
within that day as a hypothetical upstream forcing. Represent a broad reach
with rectangular cross section. Compare a linear outlet and a Manning
outlet proportional to storage to the 5/3 power at a common reference
storage. Define reference flow 100 m³/s for dimensionalization, not a
threshold. Use the configured 23.4 km reach length estimate, two-kilometre
width and 0.00011 slope, Manning n 0.04 as a rough floodplain scenario.
Bracket effective travel time by one third and three times the main value.
This is a sensitivity to geometry. No project routing or surveyed coefficient
is asserted. Set initial storage to equilibrium at measured flow, reset
after every gap, integrate implicit hourly steps, check halved step size and
all water budgets. Predict area from the average daily storage mapped to
equilibrium throughput. The rating remains calibrated only on Landsat 5
photos from other winters, not the same year and never Landsat 7.

Use the same flow, location and hold controls as before. Include an
independent alternative timing with the previous day's measured discharge
and a retrospective subday timing check at 11 am local time. Compare on
shared support. Require annual separation, lower aggregate area and
placement errors than immediate flow on both masks and infrared references
and a consistent gain across individual winters. Keep all regressions visible.
No hydraulic setting changes. No basin pump history can be inferred.
