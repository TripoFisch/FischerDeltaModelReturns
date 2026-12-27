# Which salt units reach the open tidal forecasts?

Registered December 27, 2026 UTC on 7f54b23ca960b07977ba0bc4afe02470f05f650f.
While tracing missing temperature for the habitat models we found a
possible unit error. Humboldt, Bosporus and Mississippi–Atchafalaya
fixed ocean values are written like salinities, unlike much larger
chloride numbers elsewhere. Fixed values appear to enter the same
transport path as observed chloride in mg/L. Check actual code and
publication before changing anything.

## Controls and scope

Inventory all nine public regional models and all configured open
tidal networks. Trace each fixed and observed salt input from the
authored TOML through the solver and field writer. Keep the Bay–Delta,
other solvers, biological ratings and channels without salt separate.
Use only model configuration, prior code, local tests and already
published model outputs in this diagnostic. Protect all measured
verification series, issued files and rollback. Sample one existing
published quality frame per active tidal network and record the UTC
cycle, field range, roles, hash and resolution. No observations or
new forecasts are needed to identify a dimensional error.

Check the reference conversion of 19,374 mg/L of chloride to about
35 on the salinity scale (absolute tolerance 0.001), the documented
chlorinity approximation used by the project. Compute the salinity
that would be published if the existing writer received a channel
filled with each fixed concentration. Check the original regional
definitions, network path and relevant published literature or agency
documentation before inferring intent. Preserve the difference between
a constant assumed value and a measurement. Never infer a unit solely
from a magnitude in code.

## Stop rule

Flag a mismatch only if there is independent support for the intended
units and the existing path demonstrably fails to preserve them.
Report any unresolved source or field. A failed check motivates a
separate registered implementation and regression test. Do not alter
live forecasts, historical evidence, calibration or fishing rules here.
No accuracy comparison or competitor ranking follows from this audit.
