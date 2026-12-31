# Companion test of day-two support

This companion was registered after the support audit and before computing any candidate accuracy tables. The original protocol remains unchanged.

The raw hourly lead grid follows the model clock. We score from publication, over an hour later for most of this sample. All 14,378 first-day salt pairs used a complete hourly forecast. All 13,745 second-day pairs had fewer than 24 issued hourly predictions. A control that deliberately abstains in that situation cannot lower the second-day station mean. We report that abstention even if the companion succeeds.

For the second forecast day only, construct a separate 24-point block ending at the last issued target in that day. Accept only 22 or 23 consecutive hourly targets for that day preceded by the needed one or two first-day predictions. Reject gaps, duplicate times and mixed series. Apply exactly the original wave and sharp-front operators to this trailing forecast block, then take only its second-day changes. Recenter those changes over the second-day forecast targets and apply the same positivity safeguard. For the sharper front keep the extrema of the trailing 24-point block as bounds and distribute centering over its interior values. No first-day prediction is replaced by a trailing estimate. No inferred observations or fabricated late predictions enter scoring.

Keep the complete first-day, whole-network and safety requirements from plan.md. Additionally require at least 20 supported second-day starts across ten publication dates at each target. Keep separate tables and decisions for the strict and trailing protocols. This is a partial second-day forecast test. The shortened clock is part of the result and the same archived starts contribute to both protocols.
