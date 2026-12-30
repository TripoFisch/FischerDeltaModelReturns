# Does recovering a missing river reading change which spikes pass?

Can we screen recovered samples consistently with a regular download without changing the original receipts?

Compare normal CDEC pages, an empty success followed by a complete retry and a retry containing only gaps. Exercise individual and batched reads using synthetic gauge records.

Check cached values, flags and first and last receipt times, including disputed replacements. Test regular revisions, station and sensor isolation, and recovery at the boundaries.

Reject isolated temperature excursions above the existing three degree rule when the adjacent values support rejection. Preserve multi-sample excursions, even when the peak spans cached and missing values.

Keep ordinary fetch revisions and existing query budgets intact. Apply no new physical thresholds. Require focused regression tests to pass.

Constructed cases test observation handling. They cannot establish sensor accuracy or field forecast skill.

Use synthetic observations only. The receiving store is empty before each trial. Simulate 15 June 2026 at 00:00 through 04:00 PST, then receipts 60 seconds apart. The earlier snapshot must exclude later fills. Also test the first seven reporting hours for a peak and shorter or longer synthetic windows for clock and edge guards. No external or held-out data.

Compare the unmodified adapter, SHA-256
078a216f619d59a6b88650317703cce9960cd5272bc2ed3ba5d4014ee48e56cd,
with the local candidate. Preserve clock-aligned adjacent readings as context, never write context back. Separate stations, sensors and reporting clocks. Stop if the control cannot reproduce the failures or if any existing focused test fails.

### Additional controls fixed after the first seventeen new fixture cases

Compare each newly accepted value to a regular complete download in every six-tick binary 15/30 C series, with every non-full cache mask containing the final two readings and only values passing that complete download. Exclude any mask that asks us to replace a held observation. Run each combination at quarter-hourly, hourly and daily intervals for both individual and batch requests. Alternate sparse and complete retry responses by testing both. Check missing or out-of-range neighbors, dissimilar reporting clocks, and overlapping ordinary page revisions separately. Report all failures. Reuse the original rule, and do not tune a threshold from these controls.

### Final overlap check after the sweep

The first candidate passed all 61 checks and had no six-tick disagreements. Test the remaining overlap in which two pages of the same call supply one previously unoccupied stamp. Require the regular observation to take precedence in either arrival order. Repeat the sweep if this requires a correction.
