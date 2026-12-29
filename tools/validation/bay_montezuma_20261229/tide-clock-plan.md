# Are the large warm-season stage errors a one-hour clock problem?

Registered 29 December 2026 UTC after the first gate comparisons. Several
August through October stage errors at the existing gauge approached
0.9 feet. In November those errors were closer to 0.5 feet. This is
a prompt for a clock check, not proof of a daylight saving error.

Use only the six historical development start and end dates already
registered in the gate audit. Compare observed CDEC stage at Collinsville,
Roaring River and National Steel to [NOAA Port Chicago](https://tidesandcurrents.noaa.gov/stationhome.html?id=9415144)
in explicit GMT. Preserve the exact half-hour readings common to six-minute
and 15-minute data. Never interpolate a missing measurement. Use de-meaned
levels, especially because vertical references differ. Remove NOAA samples
flagged for suspect or interpolated levels. If observations are absent,
retain missing support and no independent clock verdict.

Use a harmonic fit at periods 12.4206012, 12, 23.93447 and 25.81934 hours
plus constant and linear trend. Report the signed delay of the leading
12.42-hour component relative to Port Chicago. Positive delay means the
peak is later. Compare the observed travel delays between the four
summer-clock and two standard-clock starts. Report gaps, amplitudes,
and residuals. Test both interpretations of CDEC times before comparing
to any model. Require at least 400 matching points per start and a
greater than 30-minute improvement in the absolute seasonal median
jump at Collinsville and at least one marsh station to flag a plausible
timestamp issue. Do not choose a convention by minimizing solver errors.

Then use the unmodified model's two sides of the gate and National Steel
on the historical CDEC clock to diagnose phase and amplitude misses.
Report disagreement and compare against the Port Chicago-to-Collinsville
observed seasonality. No tide warping, EC fitting, archived boundary
changes or production decisions. The DWR operations log has a separate
independent clock ambiguity. No comparison here resolves its time zone.
Do not read the protected reserve.
