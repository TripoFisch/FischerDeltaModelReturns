# Does the short water temperature estimate transfer between seasons?

Registered December 27, 2026 UTC before this local test on the dedicated research guest and workstation. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including the local station check, one-issue reader corrected pool accounting, signed wave travel and the complete mean hold. Source and input hashes accompany the results.

Can the change in the predicted daily and lunar cycles from the last reading improve the first forecast day on other dates?

Test the six configured inflow thermometers with the same pre-issue seven-day M2 and 24-hour fit as in November. Keep its trend as a nuisance term and add only the difference between the fitted oscillations and those at observation time.

Compare °C errors by station, event and issue hour with both holds, without fitting any site or event-specific corrections.

Freeze historical cases sep03, oct03 and nov02 using each published origin and end in bay_seasons_20261227, verified against the immutable frozen-20261204 materialization and its observation store. These windows were analyzed for salt earlier. Do not open any other windows. Use the six-hourly start grid beginning at the original issue through the last complete one-day target. Use the unchanged thermal_phase method with exactly seven days of earlier history and the Delta runner's 25-hour mean and raw last value as controls. Require 75% of clock hours in training and target, last raw observation within two hours. Use only histories through the start. Never use interpolated verification values. Equal weight per eligible site and start. Report bias, absolute and RMS errors, counts, clock and site exceptions, and missing sites. Require four sites with eight starts in at least two cases, lower MAE and RMS than both controls across the supported cases and no more than a 5% MAE loss against persistence in any supported case or overall station to justify further investigation. Distinguish serially overlapping starts and different seasons. No same-issue competitor identified. These are conditional historical tests on later records. No promotion on this evidence alone.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
