# Rotterdam decision

No variant passed development. Do not open April 2024 or December 2025. Keep the prior historical method, called `current` here. For examination use `equal-strat`, the lowest mean peak error of eight full trials. It still failed three checks. The complete results include the 52 variants run on subsets.

The previous method uses a native mixing length of 440 m. When layer flow is slower than an internal wave, extra exchange near slack uses 220 m times the difference in volume flux. The trial increases this second length towards 440 m as the square of the ratio of internal wave speed to 0.25 m/s, capped at one. The crossover is a sensitivity parameter. The change exchanges salt between adjacent cells without adding a source.

Mean absolute peak error decreased by 21 mg/L across 217 tides. The trial missed low on 193 peaks. It added about five minutes of timing error and increased error at the middle sensor and in the vertical difference. A different trial, `equal-ebb`, missed the timing and middle sensor checks by smaller margins and reduced peak error by less than 1 mg/L. Neither is ready for independent validation.

Five preliminary reach tests used a layer discharge even when the common wet area was vanishing. The substep guard stopped them. We limited that contribution to velocity times common area and ran all five again. Only the bounded runs have scores. Likewise an initial California density test stopped on a scalar comparison with an array. The recorded run applies the local density factor after filtering inflow.
