# Can channel heat restore large temperature changes without losing the average?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changewaves-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Giving the channel more influence improved the size of rapid changes but made their timing and daily errors worse.

## Question

Does the adjusted thermometer forecast smooth important changes already present in the simulated water?

## Method

At the strongest day-to-day changes the mixed-air point estimate captured timing more often than its full-channel control. The channel nevertheless had lower error in peak magnitude. Test separate ways that modeled bulk conditions could affect the thermometer when a rapid thermal transition arrives.

## Measured

Recheck the seven historical 2026 launches through 334 hours at the first six and 332 on 19 November. The original six gauges supplied 50,345 readings and 46,089 exact 24-hour pairs. The added ten supplied 18,031 readings and 16,612 pairs. Five further gauges with 12,884 readings are reported separately.

Retain the strongest transition at each thermometer and launch with at least seven eligible days. Compare 39 earlier and 40 added cases including the 35 complete-site comparisons, and report the 0.5°C subset.

## Results

Registered before comparing these estimates.

At ten fresh sites, one-day memory, the net surface heat fraction and a 25-hour mean reduced magnitude error from 0.3494 to 0.3121, 0.3055 and 0.3145°C. The corresponding timing error increased from 2.54 to 3.20, 2.60 and 2.81 days.

On the observed day, the new errors were 0.5057, 0.4841 and 0.4941°C compared with 0.4770°C. Overall error in daily changes increased from 0.3482 to 0.3647, 0.3538 and 0.3604°C. The earlier six also lost ground in all three daily-change and timing comparisons.

With a four-hour delay the net surface heat method improved average levels from 0.5139 to 0.5075°C in six and 0.6763 to 0.6722°C in ten. It still worsened changes from 0.2442 to 0.2625°C and 0.3477 to 0.3546°C respectively.

## Physics

The first and third variants preserve more of the channel's rapid variability by smoothing the local correction. The second increases bulk influence when the modeled surface contribution has one sign. None verifies the path, duration or arrival of actual thermal fronts near a thermometer.

## Prediction

Removing rapid changes in the correction can buy stronger temperature swings at the wrong times. None improved the measured peak error on the day it mattered while preserving ordinary skill.

## Decision

Reject the three adjustments. Keep the prior direct thermal runs and thermometer controls for future timing work.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The complete subset of additional thermometers has only five gauges. Their repeated observations within a forecast are correlated. Treat the difference of two gauge readings as another uncertain measurement. Tiny numerical differences can be much smaller than sensor uncertainty.

These methods only change an estimated instrument response. They do not alter a channel heat budget or demonstrate vertical representativeness.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changewaves.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T19:15:19.393558+00:00.
- 2026-12-30 · Reject the three adjustments. Keep the prior direct thermal runs and thermometer controls for future timing work. Recorded at 2026-12-30T19:17:22.812573+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changewaves-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changewaves-20261230.json)
