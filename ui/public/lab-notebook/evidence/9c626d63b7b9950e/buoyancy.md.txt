# Can a tidal temperature swing matter even where salt barely varies?

Registered 2026-12-30T15:52:11.450115+00:00.

How large is the measured daily thermal density range compared with the density change from half a unit of salinity? Can the model anticipate that range without observing future salt?

A temperature contrast affects water density even when no separate saline end member is present. A fixed freshwater reference isolates thermal buoyancy and allows observation at gauges with little conductance coverage. Temporal change at a single sensor does not demonstrate simultaneous stratification.

Evaluate the six matching temperature-only sites and the seven frozen issues. Use only station starts meeting the original temperature screen. Split into disjoint 100-quarter blocks, requiring 80 valid observations with at most eight missing consecutive readings. Use 10th-to-90th percentile ranges of EOS-80 freshwater density on exactly matched times, with the interquartile range as a sensitivity. Repeat at fixed background salinity of ten. No assumed salinity is an environmental observation. Compare each density range to the density difference from the 0.5 psu threshold used by the stratification diagnostic, evaluated at the observed block mean temperature. Also contract the thermal span by 0.2°C to test hypothetical opposite 0.1°C endpoint errors. Report count of days above the half-psu equivalent by station for each case.

Use the matching direct C calculation, combined point method and held temperature to estimate the same density ranges, using only predicted values before masking for valid observations. Later observed salinity is not used. Report root mean square error in kg per cubic metre, signed bias, dates, sites and missed exceedances. Require lower error than the solver and holding for the point method overall, in each salinity scenario, across at least five starts and four stations with these differences stable after any station omission. Record interquartile sensitivity. No vertical or cross-channel inference and no salt transport edits. This question is independent of coverage in the two prior exercises.

See [shared controls and decision criteria](design.md).
