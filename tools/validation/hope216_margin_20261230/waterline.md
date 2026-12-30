# Can the flood water itself explain the station mismatch?

Registered 2026-12-30T16:12:41.011201+00:00 on the 2.1.5 research tree.

Do both flight strips independently resolve an along-channel or cross-floodway gradient large enough to explain the half-metre offset from the local stage reading?

Use the same 12 March returns, widths, clock alternatives, transform and station coordinates. Pool unwithheld water returns on the registered plateau as 10 m medians, then aggregate to 100 m medians using at least three occupied cells per square. Weight every square equally. Preserve both flights as separate folds.

Fit a robust plane per flight with slopes measured in metres per kilometre east and north. Compare its prediction on the other flight against both the unmodified gauge and an all-square training median. Also compare a plane with measured gauge anchor and a north-only free fit. Assess common-envelope coverage and station distance. Check that a uniform level fitted through the same code has zero gradient.

Summarize aggregate 100 m column and row levels, near-station support and residuals for independent overlaps. If the coverage is one-sided or a step is suggested, contrast a two-reach split at the middle of the fixed 1.98 km window. Do not optimize the partition against residuals.

Require the free plane to reduce held-flight median absolute error against both flat controls in both directions and both fitted water levels within 0.12 m of the gauge with multiple directly observed squares within 200 m. A change of slope direction between fitted strips counts against transfer. Retain unsupported alternatives and report the envelope and extrapolation.

The source surveys overlap in space and acquisition time, so this tests spatial consistency within one event. Laser height and classification can be influenced by roughness, sampling and vegetation. No inference of flow direction, channel bed or effective bathymetry without independent support.
