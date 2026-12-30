# Are the four-hour results stable when different gauges report late?

Registered 2026-12-30T17:17:19.041908+00:00.

Do the daily and tidal estimates keep their apparent advantage when only the donor or only the target is delayed, when one donor goes offline, and when holding gets a fresh reading?

A temperature estimate should never benefit from judging itself against a deliberately degraded benchmark. Compare the cases separately to identify whether the apparent improvement is caused by the source, the phase of the last sensor value, or simply a weaker delayed reference.

Freeze the previous paired harmonic candidate with median increments, modeled donor bridge and full-depth damping. Cross fresh and four-hour delays at donor and target separately, then use synchronized delays of one, two and three hours. At both synchronized endpoints withhold each of the six donor channels in turn. No extra measurements enter forecasts or fitting. Keep matched channel, corresponding delayed holding and fresh holding as controls. Check reproduction of the synchronized endpoints, support at every station, and donor fallback. Report all eight levels of stress including donor loss. Require the additional sites to pass the shared criteria for every synchronized delay and retain a mean advantage over both holdings and channel after each omission. Exact launch-block resampling and sign swaps compare the two endpoints to fresh and delayed holding and water. A range spanning zero cannot support a reliable gain. This diagnostic does not license a delay policy.

See [shared controls and decision criteria](design.md).
