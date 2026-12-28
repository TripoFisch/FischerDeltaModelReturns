# When is a single salt reading a poor guide to the daily mean?

Registered December 27, 2026 UTC before this local test. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379`.

Can the modelled tidal range identify where holding a point observation distorts the background?

Repeat the slow salt study on identical complete blocks. Only change the background when the last reading is strictly outside the entire forecast range. Move by half the distance to the nearest end of that range. No gauge-specific switches.

Per-site paired RMSE versus prior model, DSM2, last and first experiment. Changed blocks, bias and losses by issue family.

Same frozen thirtyfirst inputs, units, chronology checks, exclusions, blocks and selection rules as delta-slow-salt. No second settings or retuning. An in-range value may be any phase of the tide. Move all hourly predictions identically to preserve the within-block range. The complete blocks form historical diagnostics, already examined. Retain a candidate for future validation only if a majority improve overall and in each substantial group, no aggregate site loses more than 5% vs promoted and the number of aggregate wins over DSM2 does not fall. Do not replace the solver or adjust any issued run.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
