# Do simultaneous supply and withdrawal bypass Tom Paine’s end cell?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-terminal-sweep-20261229.html) · Suisun Marsh · 2026-12-29 · completed

A flow-based estimate of net water passing the pump reduced average Tom Paine error by 28%. It again failed the surveyed gauge on September’s last day. A complementary mechanism changed little.

## Question

Can the observed disagreement between source water and terminal measurements be explained by the fraction of water sliding past the intake?

## Method

Use two opposite water-dependent exchange rules. Conserve the salt transfer between a junction and its first cell and compare both with the archived water and unchanged routing.

## Measured

The same six windows, regional, held and individual lead scores, mass, substeps and demand checks as the conservative feedback study.

## Results

Prescribed flow, local demand and net water direction agreed to 0.000001 m³/s or better. Both rules preserved the original water histories, tracer step counts and all samples away from Tom Paine. The largest local swept fraction was below 0.078 and relative terminal imbalance below 1.6 × 10⁻⁸.

Allowing net throughflow to exchange with resident water reduced registered error from 472.18 to 340.24 µS/cm over the five complete periods. Four registered periods improved. At the platform all five improved, reducing the mean from 572.82 to 337.82. The later November 19 supplement moved from 475.81 to about 449 at the registered point.

On the surveyed platform September’s last day worsened from 211.36 to 232.59 µS/cm, a 10.04% increase. The hourly comparison worsened from 212.09 to 232.99. Removing the most influential reading left an 18.81 loss. All four scale checks still showed a loss.

Tying the interaction to overlapping pump and supply rates instead reduced mean error to 467.25 µS/cm at the registered point and 571.05 at the platform. At both locations only two of five periods improved. Neither rule beat the two-of-five holding result at the main sensor.

The 233 paired regional periods averaged 433.93 µS/cm originally, 431.09 with throughflow contact and 433.82 with overlap contact. All three beat holding in 96 of 231 periods. No matched DSM2 position changed. The target itself has no matched competitor.

## Physics

The paired flow limits use only the actual modeled withdrawal and terminal flux. They establish sensitivity to which water the withdrawals remove. They cannot determine whether field conditions correspond to either limit.

## Prediction

The net-flow hypothesis repeats the failure of full resident mixing. Its nominal main-station result masks the loss at the surveyed location. The opposite hypothesis avoids large losses but fails the minimum count of improving periods.

## Decision

Reject both as replacements. Reserve the doubled-clock and survey challenge for the earlier partial geometric exchange that met both nominal safeguards.

## Limitations

The direction of flow is modeled. There are no concurrent pump intake samples or direct intake fractions.

## Reproduction

Use the verified mzero baseline and transfer schedules from the terminal feedback trial. Run tp_sweep_flow.py CASE ARM for mnet and mopp on aug19, oct03, nov02, sep03, oct18, nov19. Finish with tp_sweep_flow.py score tp-sweep-flow aug19 oct03 nov02 sep03 oct18 nov19.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed both hydraulic alternatives and retained the surveyed September veto.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-terminal-sweep-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-terminal-sweep-20261229.json)
