# Does a finite salt supply stop the deep layer from accumulating too much salt?

A weak scalar diffusivity allows a large contrast to build at Van Sickle. Does replacement of the original two layers by through-flow avoid this drift?

## Design

Use an adjacent-reach box centered at the station. In each layer start at the same imposed midpoint concentration plus or minus half the previous vertical jump. Each inflowing end member has the observed lower concentration at that end. Compare full replacement over a full chord with a half-chord distance to either boundary. With lower and upper speeds U ± δ, compute the residence loss using their average absolute speed, allowing two ends to feed during opposition.

Compare an exact constant-source differential equation dJ/dt = 2 δ G − (K + (|U+δ|+|U−δ|)/L) J with the corresponding explicit two-box inflow calculation using exponential replacement by west or east end members over half a chord. Include the finite bound |J| ≤ |Cwest−Ceast| alone and an open-memory control. Use the 1981 scalar, 300-second primary and 60-second sensitivity updates, actual pressure, sampled thickness and the 7.92 m gauge separation at CM24. Test an additional scalar limit with mean throughflow only. No fitted residence time.

Track the imported and exported salt explicitly during exponential replacement. Preserve the incoming column mean for the signed anomaly step. Check that reversing both station order and velocity leaves the vertical prediction unchanged. Preserve equal end members, nonnegative concentrations and a declining or constant scalar spread under neutral renewal.

## Evidence and decision

Require consistent velocity and concentration gains against both the split and open-memory controls, acceptable comparable timing and no evidence of the accumulating layer at CM31. Report all gauge support and pressure sensitivities.

## Calendar and protection

Source 419b6536f7ec3e92729cb34c844d877c11405913. Days 1–28 UTC in August 2021, January 2022 and August 2022 only. Two preceding days of conductivity allowed. No new queries, no 2023 or May, June or September 2022 measurements, protected salinity, gate tests, forecast or deployment. These are known retrospective campaigns.

## Limits

A local renewal model discards actual incoming vertical structure and the diagnosed midpoint concentration is reimposed. Vertical conservation alone does not validate a network salt budget.
