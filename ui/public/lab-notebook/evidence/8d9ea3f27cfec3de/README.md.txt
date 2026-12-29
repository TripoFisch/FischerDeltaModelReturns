# A field equation meets a physical gate in Louisiana

A submerged flap can be light enough for the water to lift it almost out of the way. A model that needs a large head difference to open such a gate will understate flow. That is what happened when we scaled a relationship from the [2005 A3W pipe survey](../bay_berms_20261229/receipt-survey.json) by the size of the gate alone. We rejected that transfer.

## What the laboratory measured

The [Bureau of Reclamation's 2006 Black Bayou study](https://www.usbr.gov/tsc/techreferences/hydraulics_lab/pubs/HL/HL-2006-04.pdf) used a 1:4 Froude-scale model of one 10 ft by 10 ft box culvert. The proposed project had ten barrels to drain fresh water while limiting salt ingress. The model's acrylic gate matched the submerged prototype weight to within 1% under scaling. Its dry weight did not scale as closely. The hinge, foamed inserts and partial submergence also affect behavior. Report pages 3–7 give the scaling, apparatus and measurements.

We recovered all 24 pairs from figures 3 and 4. Two head settings, three insert counts and four flows per group give very small samples. The lower setting had the outlet just submerged. The higher setting had about 2 ft of head over the crown. A venturi measured discharge. The piezometers measured loss over the installation including the culvert. The report describes a changing tailwater protocol, warns that resolving a separate gate loss would be difficult and gives no universal capacity curve.

All errors below are **prototype feet of head at measured flow**. They cannot validate an Alviso discharge forecast or separate the loss due to the gate. The area in the velocity calculation is 100 ft² and represents one barrel. The report already applies the length factor of 4, the discharge factor of 32 and the weight factor of 64.

## What happened

| Pressure loss estimate | No inserts | Two | Four |
|---|---:|---:|---:|
| Sturgeon reference coefficient 0.65 | 0.0910 | 0.1138 | 0.1107 |
| Coefficient fitted at A3W | 0.1923 | 0.2180 | 0.2119 |
| A3W additive losses scaled by height | 0.3959 | 0.4213 | 0.4156 |
| Same losses in absolute head units | 0.2083 | 0.2329 | 0.2283 |
| Same law with measured opening head | 0.0195 | 0.0339 | 0.0348 |
| One barrel velocity head | 0.0184 | 0.0297 | 0.0314 |
| One conduit fit plus plate loading from the weight chart | 0.0146 | 0.0206 | 0.0192 |

Each entry is the root mean squared error of eight readings. The [transfer test](transfer.json) fixed the [Bay fit](learned.json) before reading the lab series. The laboratory's independently reported opening heads nearly eliminated the excess head predicted by height scaling. The simple kinetic control did even better in each insert class. The hardware matters.

The last two rows come from an [exploratory follow-up](torque.json). Its last row needs additional information. We fit one conduit coefficient at one water level on the no-insert group and used it at the other level, then swapped the roles. The submerged weight was inferred from figure 12 using measured discharge. This is a mechanism check. Its aggregate improvement conceals a reversal. At higher water with no inserts, one velocity head missed by 0.0058 ft, while the fitted plate missed by 0.0140 ft. Its gate-angle error there was 17.4°, worse than the 14.3° from simply assuming 45°. A curtain-like opening estimated that angle much better, within 4.4° RMS, but also failed the full loss test.

No tested law met the safety checks across depths, inserted buoyancy, measurement perturbations and removing one trial at a time. Four inserts also made closure unreliable in the reported tests. A static one-way formula alone does not resolve that operational risk.

## How the comparison works

Write e = (Q/A)²/(2g), H for total imposed head and x and d for the opening and drag scales. The transferred series law solves e = H / [1 + (x/H)² + H/d]. The product version adds x²/(Hd) to that denominator. The threshold version uses e = (H − x)/[1 + (H − x)/d] after opening. We solve for H at each measured discharge and keep H − e separate. Measured system losses sometimes fall below e. Missing boundary geometry and pressure recovery preclude treating the excess as an observed gate loss.

The follow-up estimates gate opening angle θ from the vertical. The curtain approximation balances L sin³ θ against 2e cos θ. The plate uses L sin θ against 2e cos² θ. L is either the measured head required to initiate opening or the weight-derived equal-arm load. The model adds a loss L sin θ cos θ to a fixed or separately estimated conduit multiple of e. These are exploratory approximations to the force balance.

## Checks on the measurements

The [coordinate audit](vectors.json) uses the native PDF paths and the outlines of their markers. The point-gage reading increment was 0.0005 model feet. Allowing a full increment at both ends gives 0.004 prototype feet. We added one plotted marker radius in each direction for a separate sensitivity. This is a stress test, not a confidence interval or a complete venturi uncertainty estimate.

* In the no-insert, higher-water case, the two direct representations agree within 0.181 ft³/s and 0.00011 ft. Yet the first dimensionless loss coefficient in figure 11 differs by about 1.60 from the value computed directly from figures 4 and 6. That exceeds the allowance.
* Two middle angles for the two-insert, higher-water series differ by about 10° and 5° between figure 5 and figures 11–12. The [first check](laboratory.py) stopped. The [follow-up](audit_angles.py) retained the head and flow pairs, recorded both conflicts and excluded those two points from the weight calculation. Both angle readings appear in the follow-up error comparison.

See the [replay guide](reproduce.md), [source identities](sources.json) and [compact checks](checks.txt). All results are local experiments from 29 December 2026. Operational files are unchanged.
