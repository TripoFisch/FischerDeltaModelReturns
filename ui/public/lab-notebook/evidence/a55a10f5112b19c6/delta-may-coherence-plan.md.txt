# Can the channel retain a sustained weather signal while ignoring a change of sign?

Registered before evaluation on December 29, 2026 UTC.

A run of cold days may change water temperature more than a single cold forecast between warm days. A warm and cold sequence can also cancel in the heat balance.

After five days compare two hypotheses with smoothing and the frozen discount. First multiply the current air anomaly by the absolute sum divided by the sum of absolute values over the trailing three days, zero if all are zero. Second apply the station water retention to a causal running air average initialized at day five and update it daily with the new air anomaly weighted by one minus retention. Keep the existing water response after this filter.

Use the same full, week two, day 14, tail and 5% site gates against short and seasonal for each region each year. No region-specific selection or retraining. These are separate exploratory mechanisms tested on common outcomes.

Sturgeon 2.1.3, development study. Use the existing 12 stations in two groups, 22 daily 08 UTC starts May 26 to June 16 in each of 2023 and 2024. Score the next 336 hours through June 30. Water history stops at issue by measurement time. Original receipt time is unknown. Require at least 18 paired hours for a daily mean. Keep unsupported sites on the reference. Overlapping dates, prior use as input history, and small geographic coverage limit independence. No protected windows or new fitting. Preserve the controls, dates, source records and all adverse changes.
