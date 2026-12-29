# Is energy lost in a train of bends or mainly in its sharpest turns?

Registered on 29 December 2026 UTC before the indicated numerical trials.
Use the six historical development starts from the Bay hybrid research
archive, Sturgeon v2.1.3 with its guarded salt restart and unchanged eight
excluded sites. The 2026 archives begin on August 19, September 3, October 3
and 18 and November 2 at 08 UTC for 336 hours and November 19 at 12 UTC for
332 hours. Preserve observed boundary reconstructions and all external inputs
except the stated gate changes. No independent holdout. Leave the protected
reserve sealed. No production changes. Compare against the previous margin
control at identical observed times. These replays cannot establish skill on
a live 14-day forecast.

## Why this comparison

The first pressure study treated every change in the velocity vector
over a channel width as a separate energy loss. That helped flow and
the original conductivity comparison, including 16 of 21 DSM2 wins.
It still raised Hunter Cut error by 6.24% on November 19 days 3–5 and
lost one last-day comparison against the latest gauge reading.
The affected station was National Steel on November 2. Hunter Cut had
68 supported points in its adverse band. Both masks remain unchanged.
Both failures are known when registering this follow-up. Keep every
station and date, the channel sectors in the prior study, the archived
gate series, all starting observations and all exclusion rules.
No adjustments to the restoration islands or the model calibration.

The [FHWA channel-stability guidance](https://www.govinfo.gov/content/pkg/GOVPUB-TD2-PURL-gpo161213/pdf/GOVPUB-TD2-PURL-gpo161213.pdf#page=178)
uses bend radius relative to channel width, and describes lower losses
at radii around 2–3 widths. [Blanckaert's laboratory study](https://doi.org/10.1029/2008JF001137)
showed nonlinear secondary currents and losses in a sharply curved
open channel. [Blanckaert and de Vriend](https://doi.org/10.1029/2009JF001301)
analyze momentum redistribution in curved channels. These references
motivate testing dependence on curvature. They do not prescribe a
dissipation coefficient for this marsh. The simplified rules below
are hypotheses. Their units, geometry checks and limits must be visible.

## Two fixed alternatives and a sensitivity that can disprove them

Use the same seven channel centerlines as the pressure plan. Retain
the original limits on reach 511, the one-width averaging of line
positions, the reference width and hydraulic radius at +1 m NAVD88,
and the energy-to-Manning conversion. Recover the original loss
coefficient by summing squared sines of the signed turns between
successive one-width pieces. Verify this recovers all seven earlier
coefficients to relative tolerance 1e-8 before running.

* **Shared turning.** Momentum does not reset at each centerline vertex.
  Distribute half the signed angular change to each of its two neighboring
  pieces and sum squared sines of those net turns. The two half turns
  at the ends are included. This conserves the signed total turning
  angle, lets consecutive turns in the same direction reinforce one
  another, and lets opposed turns offset within one width. It is
  symmetric when the tide reverses.
* **Sharp turns.** Give the additional loss only to segments with an
  effective radius below two widths. For equal one-width pieces,
  radius divided by width is approximated by the reciprocal of the
  absolute turn angle in radians. Sum squared sines only above 0.5 rad.
  Keep the original channel resistance everywhere else. This tests a
  separation threshold. It does not imply there is no drag elsewhere.
* **Robustness.** Move the start of one-width sampling by a quarter,
  half and three quarters of a width along each of the same centerlines.
  Report the spread of both alternatives. Simulate the mean over all
  four offsets for each alternative as a placement sensitivity only.
  If an arm succeeds solely with a particular sampling origin or changes
  the direction of the salinity and flow effects, hold the result for
  geometry review. No choosing a favorable offset.

For each coefficient table, run every date with the original
single-channel salt solver and fixed gate rules. Except for the seven
eligible momentum coefficients, preserve all inputs, code and clock
handling from the previous pressure study. No coefficient is fitted to
the observations.

## Pass and stop

Require the pressure study's unchanged imposed stage, nonnegative
concentrations, numerical budgets below 1 ppm and matched time axes.
Require lower mean absolute relative phase error and measured National
Steel flow RMSE on at least four of the six dates together and in
the six-date mean. Also enforce every original broad conductivity,
regional flow, marsh, last-reading and DSM2 safeguard from the gate
study. Record all wins, losses and worst periods on the same masks,
particularly the two known losses. Keep all four-offset sensitivities
separate. A successful primary arm requires the full original safeguards
again in the matching four-offset sensitivity. A failure of either
observation comparison precludes a recommendation. No 2025 data,
protected validation period or new western challenge observation.
A passing research arm can be offered for combined checks only.
No change to the installed model.
