# Why the Feather release and Gridley flow disagreed

Two different problems appeared during the summers studied here. In June 2023 the release reported at Thermalito disagreed with its own outlets. In June 2026 the outlets agreed but the downstream water level stepped sharply after a long outage and again two weeks later. We kept all of the original readings in the scores.

One promising change separates the travel times of the two water paths. The pulse through the low-flow channel has farther to travel. We let that part of the change arrive over three to six hours, keeping the rest at three hours. The table compares the same Gridley gauge readings at forecast hours 1–6. Error is root mean square discharge error in cubic metres per second. Smaller is closer.

| Summer | Matched pairs | Hold last reading | Previous three-hour model | Spread low-flow arrival | Changes caught, before → after | False calls, before → after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023 | 10,115 | 6.28 | 5.75 | 4.92 | 272 → 287 | 190 → 121 |
| 2024 | 10,383 | 9.39 | 5.11 | 5.07 | 262 → 267 | 38 → 33 |
| 2026 | 8,291 | 6.43 | 4.90 | 4.89 | 83 → 83 | 11 → 11 |

Each hour can be forecast at several leads. This is a comparison on familiar dates, with one hour of input withheld. The direction held with two hours withheld and both clock interpretations. Repeating the comparison after removing each full week preserved the direction in the primary view. Resampling whole weeks allows a small loss in 2026. At 12 hours the 2024 root mean square error rose slightly. Day 14 was mixed. A new period is needed before adopting even the short-lead change.

## What this means for the ecosystem

The previous temperature and flow screen was triggered by measurements on five separate dates in 2024 and 2026. The 43 forecasts for those dates caught one. Simply providing the observed future flow to that thermal forecast would have caught nine but generated 14 false calls. Providing future temperature instead would have caught 13. The water temperature, the release and their timing all need work. These are diagnostic thresholds, without evidence of fish abundance or mortality.

## What can be checked

- [Methods and limitations](methods.md) trace instruments, hydraulic assumptions, horizons and model comparisons.
- [Weekly operating updates](notices.md) link each comparison back to the dated source.
- [Reproduction](reproduce.md) explains the sealed inputs and offline verification.
- [All changes in 2023](correction-2023.json), [2024](correction-2024.json) and [2026](correction-2026.json) include clock, missingness and block sensitivity.
- [Ecological screen](heat.json) keeps issue counts and distinct observation dates separate.

No gauge, routing parameter, model forecast or public map changed.
