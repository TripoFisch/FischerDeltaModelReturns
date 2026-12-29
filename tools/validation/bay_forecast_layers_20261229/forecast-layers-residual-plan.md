# Can a local salt history anchor the tide-driven forecast?

Does a physics forecast carry useful timing once the unresolved salt reservoir and site response are estimated entirely before launch?

## Design

Retain the unchanged causal profile model and prelaunch harmonic mean velocity. Reconstruct the profile at historical mean velocity and lower gradients. At each site estimate a prelaunch mean residual for signed half-shear and measured vertical difference. Compare a mean offset, direct seven-constituent residual harmonics, and a centered linear projection onto the profile that shrinks the response to zero using one extra sample-variance equivalent of prior information. Do not trim or tune the forecast by target behavior.

For a separate candidate, extend the previous one-hour current-memory regression with the simulated half-shear departure. Add a salt regression on the same bounded lagged-current terms, with and without the simulated vertical difference. For physical plausibility preserve the identical predicted current mean. Include an unmodified comparator and a nonnegative-jump sensitivity. Evaluate Toland separately because its reversed readings make that assumption suspect.

## Evidence and decision

Beat both the measured mean and direct harmonic jump at every eligible Bay Point issue. Assess current RMS against the independent lunar and memory controls and include detection failures and lost turns. Use exact time masks and whole-day score bands.

## Calendar and protection

Source 6309a0b3d07a467502d90a16276b7fcfcb024f0d. Days 1–28 UTC in August 2021, January 2022 and August 2022 only. Up to two preceding days of conductivity allowed. No new queries, no 2023 or May, June or September 2022 measurements, protected salinity, gate tests or deployment. Forecast issue 00 UTC on day 15 with inputs ending strictly earlier. These replays use revised historic archives and cannot establish as-issued availability. Each historical season has appeared in earlier diagnostic work.

## Limits

Site response is calibrated only in the prelaunch fortnight. A corrected sensor prediction does not establish a conservative model update.
