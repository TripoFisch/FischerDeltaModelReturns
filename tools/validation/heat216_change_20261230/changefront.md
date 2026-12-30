# Can the regional crossing time of a weather front improve the air temperature forecast?

Registered 2026-12-30T18:41:37.236447+00:00.

Can a moving temperature front preserve information lost when we average the west and east at each hour?

A warm or cool front can arrive at different hours across a river network. One concurrent average reduces sharp transitions and risks giving a mixed signal to all channels. The existing forecast provides western and inland temperatures and modeled eastward travel in six hours.

Interpolate the three raw forecast cells in time. Evaluate a response near the midpoint of the west and east locations by shifting the western cell backward in time and the two eastern cells forward by half the estimated crossing time. Use three hours divided by the previous eastward travel fraction alpha, limited to six hours. Weight that reconstruction by alpha, reverting to simultaneous regional means at zero eastward motion. At either end use the simultaneous average if either shifted time is unsupported. Apply the usual first-day join. Alternatives freeze the crossing half-time to three hours with alpha weighting or reverse the two shifts. Use shifts only within issued weather, never on observations or within the hydraulic solution. Use all frozen aircell runs, station coordinates and matched airport and marsh reporting times. Keep the original air, regional, daily-change and their equal two-weather air mean as controls. Check each existing point score, signed daily errors and exact pre-issue conditions before new results. Require lower mean daily signed-error RMS, lower equal-station full and later-week errors, improvement on five of seven launches and all single-launch omissions versus regional and equal air at both 15- and 30-minute tolerances. Inspect all four stations separately. Report failures. No live weather claim. Any water trial is a separately registered follow-up.

See [shared controls and decision criteria](design.md).
