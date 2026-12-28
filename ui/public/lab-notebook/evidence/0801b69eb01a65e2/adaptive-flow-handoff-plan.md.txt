# Does keeping the flow inside subdivided steps recover the missing marsh water?

Registered on December 28, 2026 UTC before inspecting the new calculations.

When a whole step fails and the solver divides it, does a single blend of the two outside endpoints discard the actual water passed?

Record accepted durations and internal end flows during adaptive hydraulic steps. Compare unchanged single-step averaging to the sum of duration-weighted scheme means for channels, pool openings and lateral inputs. Leave integrated flooded-face counts and end states alone. Verify all original instantaneous hydraulics by reconstructing the previous water and matching every control hash. Match the timing of any large channel discrepancy to a subdivision. Repeat the signed 25-hour and 300-second continuity checks across 553 channels, before and after. Replay reserve-only on the two November starts and the Old River control on all four. Compare matched gauges and network tracer balance. Report any effect on skill separately.

Retain a numerical repair locally only if subdivision explains the original error, all flagged marsh blocks clear, network flags decrease with none new, ordinary steps are identical, tracer balance is below 1 ppm, and there is no gauge-band RMS regression over 5 percent or lost overall primary win against holding. Require independent transport and solver tests including multiple unequal durations. Keep as a study patch if compatibility cannot be demonstrated. No claim of predictive gain without a separate skill trial.

New hypothesis after tighter Newton tests moved the errors to different 25-hour blocks. Use the four frozen historical starts with original operations and boundaries. No tuning. Only change the flow averaging at the handoff into transport for the expanded operated run. No external publication. No inference about protected, prospective or DSM2 performance. Check new code on the offline compute server. Include solver and transport tests.
