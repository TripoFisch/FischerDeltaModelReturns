# Should the temperature forecast switch air scenarios as the water loses its starting heat?

Registered 2026-12-30T18:34:38.684158+00:00.

Can a gradual shift between forecasts keep the paired level improvement and the earlier daily response?

The amount of starting heat retained by the modeled water decays with surface heat-loss slope divided by its heat capacity per unit area. In the early stages one air solution may retain local history, whereas later a spatially averaged weather estimate could be less sensitive to long-lived air bias.

At each quarter, compute the exponential of the negative cumulative local heat-loss coefficient times the step divided by volumetric heat capacity and water depth from the original issued trajectory. Exclude the first forecast step so the initial weight is exactly one. Give that weight to the original physical estimate and the remainder to the mean of regional and daily-change air estimates. Apply the same weights to corresponding channel water. Alternatives reverse the weights or use a fixed one-day relaxation time. Verify matched controls and all standard checks on both reporting clocks. Do not estimate any time constant, vary the rule by geography or consult post-issue temperature data for weights.

See [shared controls and decision criteria](design.md).
