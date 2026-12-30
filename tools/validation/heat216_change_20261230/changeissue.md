# Does the single-run weather alternative survive incomplete delivery evidence?

Registered 2026-12-30T18:52:53.727815+00:00.

Can the mixed-air candidate be reconstructed from issue-time arrays alone while refusing incomplete, stale or late weather?

The combined regional and persistent air estimate performed better on whole temperature and daily changes in both groups, but some uncertainty intervals still overlap a loss. A mathematical improvement cannot be used when the required fields have not arrived.

Build a portable temperature and saturation-limited dew input from seven days of prior air and dew, the pre-issued weather trajectory at three distinct forecast cells, explicit publication, source sample and receipt times and a requested supported end. Reproduce the exact regional plus retained daily-change air driver quarter by quarter. Require a complete prior week, positive fixed three-hour weather spacing with the first valid hour within three hours, exact 15-minute output support through at most 14 days, no extrapolation beyond the last meteorological sample, explicit receipts unless flagged as retrospective, and rejection of every late or missing critical input. Check that unsupported later forecast knots cannot affect accepted quarters. Test on all seven authorized launches. Examine clock uncertainty and late receipt refusal. Do not extend the water horizon, mark a forecast issued or change the solver.

See [shared controls and decision criteria](design.md).
