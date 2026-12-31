# Can the timing and shape of the issued tide explain two conductivity misses?

Earlier work found that Rio Vista flow reversals came early by roughly half an hour in magnitude (delta-reversal-audit-20261228). At Grant Line, surveyed width changes motivated extra spreading (lake-pressure-width-20261229), and the meter and the barrier sit at opposite ends of the canal (grant-followup-operations-20261229). Neither observation establishes the timing of conductivity. Delta-sampling-20261231 found that within-day variation accounted for most first-day squared error at both sites even under rotated observation masks.

## Information boundary

Freeze the Delta publication sample ending at 00 UTC on December 31, 2026, from delta-halfday-20261231. Reproduce all 420 paired station and lead-day scores and all 67,679 forecast pairs before interpreting any trial. Require the same issue, public time, reference and reading as the paired audit. No published number changes. For each issued Sturgeon forecast, prepare candidate time series before looking at measurements, using its own original hourly predictions only. Do not condition any forecast on a competitor, a held reading, a later issue, actual weather or sensor availability. A test can use later target values already inside the same published forecast. Observations and the competitors enter scoring only.

Use each publication-relative 24-hour day independently. Act only on the first two days and only when the raw forecast has all 24 distinct hourly predictions with no ambiguity. Leave all other targets as issued. Use all matched observations in the score and also report the fully measured first-day sample. Compute an issue-day mean from the forecast hours and preserve it. Do not infer tidal amplitude from day 14's sparse output.

## Alternatives fixed before scoring

Fit a line and the principal lunar semidiurnal wave together to each eligible 24-hour forecast block. Use a 12.4206 hour period as a tidal scale. This short projection cannot resolve neighboring constituents. Keep the line and residual unchanged, adjust only the wave and center the change so the hourly mean stays fixed.

1. Test the leading hypothesis with a half-hour lag, the round scale suggested by the independent Rio Vista flow audit. An opposite half-hour advance is the sign control. Neither is selected using this archive.
2. Test unequal travel times with half of the signal traveling at the resolved time and half split equally between paths one tidal radian faster and slower. This attenuates the wave without net phase shift.
3. Test reversible storage with half passing directly and half exchanging through a first-order reservoir over one tidal radian of time. This damps and delays the wave.
4. Test an opposing possibility, an artificially diffuse front. Map the fraction between each forecast day's two extremes through a bounded cubic, f squared times (3 minus twice f). Center the change and scale it back if necessary to keep the original extrema. This is a hypothetical sharper sensor transition, independent of the wave fit.

Use the same constants at every site. Uniformly shorten any perturbation that would make a value negative. Diagnose these as station predictions only. Preserving a daily arithmetic mean does not demonstrate salt conservation or prove a change in a channel.

## Comparisons and decision

The primary sites are Grant Line Canal and Rio Vista. Compare first-day root mean square error and within-day root mean square error after removing each start's mean signed error. Check the second day separately and report all 14 days including the unmodified later days. Compare with DSM2 on identical readings and with holding the last reading only where captured before publication. Test all 23 conductivity sites. Check the two salinity sites separately in their own units. Count wins, regressions above five percent, equal-station means, support and sensitivity to omitting each publication date. Overlapping starts are not independent.

A candidate for independent replay must improve both target sites' first-day within-day errors by at least one percent, lower each total error relative to Sturgeon and DSM2 and still lower each total error against Sturgeon with any one publication date omitted. Require at least 20 complete hourly starts on at least 10 dates at each target. Require no second-day total loss at either target, lower average station error across conductivity on both days and no individual total loss above five percent across conductivity or salinity on either day. Keep the opposite sign as a diagnostic only. If the gates fail, retain the issued control. A pass still needs a separate season and a mass-conserving test before any operational change.
