# Does a local temperature anomaly arrive all at once or change with each thermal pulse?

Registered 2026-12-30T16:53:49.586626+00:00.

Does continuously supplying the shared thermal change improve forecast events after accounting for surface relaxation?

An exponential damping from launch weakens every forecast adjustment equally at a given lead, even if the atmosphere heated the upstream water only recently. An arriving increment should survive longer than water heated at launch. Also test the possibility that the measured point follows local water during a tide but feels a vertically mixed atmosphere over a longer period.

Using the fixed thermdecay point forecast and identical hydraulic and meteorological derivatives, define D as the routine trajectory minus the simulated local channel. Initialize the retained anomaly at D on the first quarter. Each later quarter decay the previous retained anomaly for that step, then add the new D minus the preceding D. Add the retained anomaly to local water. First alternative supply the whole median trajectory including its faster fluctuations through the same time update. Second alternative use atmospheric damping from launch on the whole median trajectory instead of the local-fast routine trajectory. Keep common samples and prior data only. Require the thermfront-gates.md criteria, improvements over thermdecay damped and routine transfer on full-level, daily-change and second-week means, and the previous six-point safeguards. A point memory calculation conserves no additional bulk water or heat. Keep the previous six-group distinction.

See [shared controls and decision criteria](design.md).
