# Do transport time and storage explain chemistry at four aqueduct stations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-intake-alternatives-20261231.html) · Canal transport · 2026-12-31 · completed

Using stored water from Clifton Court Forebay lowered both errors on all five eligible days at Banks. Neither transport correction passed at Jones, and no uninterrupted passage was available on the North Bay feeder.

## Question

Does a forebay concentration better follow the second Banks instrument? Do time-of-flight corrections at a finite channel boundary improve the salt and temperature history at Jones, Barker Slough and Cordelia?

## Method

Apply the original historical matched-hour rules, cutoff and metrics to the official DWR HBP station and to Barker Slough BKS and Cordelia CPP. Reuse only the unchanged archived TRP sensor data. Mark Jones outcomes exploratory since its previous channel error is known. Require a distance under 500 m on the correct route, keeping any second segment satisfying the threshold as a sensitivity. Check 13 is excluded on location alone. An intake gate cannot substitute for a station on the downstream aqueduct.

Keep the direct two-version comparison. Also compare the pool concentration with connected-channel concentration at HBP using the same pumping rates and canal travel. Where one feeder connects to a pump, route its midpoint concentration through the remaining half length using signed flow divided by cross-sectional area on 15-minute intervals. Require both channel ends to agree on direction throughout travel. If flow reverses or dries before the target is reached, report that sample unavailable.

Independently reconstruct the source at the upstream junction as a mean of concentrations weighted by strictly incoming end fluxes. Exclude any unmodeled pool and any time with positive external influx above five percent of accounted inflow. Route the result through the whole final feeder and then the canal. This is a diagnostic alternative. A section mean can also be a poor estimate of concentration at a junction.

Show each alternative against the ordinary branch on its own exact paired set without dropping hard hours from the reported ordinary scores. Apply the same daily block criteria and simultaneous temperature and conductivity checks. Treat BKS and CPP as linked observations along one path. Do not select an arm for operation from this reconstruction.

## Measured

Source time, direction coverage, residence time, number of usable samples and matched RMS, signed bias and median absolute error for each quantity. Both weather and trajectory forecast holdouts remain unopened.

## Results

Registered before collecting HBP, BKS and CPP observations or testing a travel correction. The Jones direct-model error was known from the earlier test.

At Banks HBP, 143 common hours yielded a fall in conductance RMS error from 115.72 to 69.89 µS/cm and in temperature RMS error from 1.184 to 1.043 °C. Bias improved from +102.68 to +39.56 µS/cm and from −1.045 to −0.902 °C. Both measures improved in all five qualifying blocks. The neighboring segment agreed over 142 hours. These are two views of one meter.

At Jones, carrying water through half a channel or from the preceding junction gave conductance RMS of 142.81 against 142.93 µS/cm across 147 hours, and 140.38 against 143.63 across 143 hours. Both alternatives increased absolute bias and failed the temperature day test.

At Barker Slough and Cordelia, the alternate transit approaches lacked continuous through-flow. The Sturgeon and DSM2-fed controls gave conductance RMS of 131.54 and 131.54 µS/cm at Barker across 122 hours and 80.16 and 80.12 at Cordelia across 117 hours. Temperature RMS was 1.034 against 0.841 °C at Barker over 144 hours and 0.599 against 1.209 °C at Cordelia over 117 hours. Neither station is an independent replicate of the other.

The matched-hour isolated-jump test removed no observations. The short Banks window and unverified sensor depths still limit inference.

## Physics

The pumping point is an endpoint. A section averaged over a long feeder cannot simultaneously represent water arriving at its downstream end. The alternative estimates transport from the channel midpoint or from the previous junction, then carries the resulting concentration down the built canal. A separate forebay instead has an explicit modeled volume and concentration.

## Prediction

Retain the earlier Banks trial as missing. At the second Banks meter the storage hypothesis should affect both level and timing. In other systems, finite travel time and an incoming-flow-weighted donor can improve endpoint alignment without fitting rates to the local sensor. Require evidence from more than one waterway.

## Decision

Take the Banks pool to a separate prospective test. Preserve the connected-channel control. Retire both simple Jones delays as candidates on this evidence and investigate storage through North Bay flow reversals.

## Limitations

HRO hourly chemistry is entirely missing. HBP is a distinct site at the same facility. The historical replay may include upstream assimilation. No temperature change along modeled canals is included in these alternatives.

## Reproduction

Use the same privately retained issue as the native field experiment and publish code and aggregate receipts only.

Use the archived 01:15 UTC regional cycle and station receipts. Follow the commands in tools/validation/canal_pump_views_20261231/README.md. Verify the sealed vectors before scoring.

## Record history

- 2026-12-31 · Registered the independently named DWR instruments and both feeder-channel hypotheses after the absence of a usable HRO series.
- 2026-12-31 · Opened the four-site historical errors only after locking all alternatives for the 06 UTC prospective window. No runtime choice was made from this reconstruction.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-intake-alternatives-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-intake-alternatives-20261231.json)
