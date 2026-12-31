# Can a separate inlet sensor identify the water reaching Banks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-banks-gate-memory-20261231.html) · Canal transport · 2026-12-31 · completed

A separate measurement at the inlet improved historical conductance at Banks but the temperature test failed in fall. The corrected model also lost a later test against holding the latest Banks reading.

## Question

Do the last complete tide-scale hours observed near the entrance change the sign or magnitude of the Banks error? Should an inlet discrepancy be transported directly, mixed through storage, or separated into two stages as water crosses the basin?

## Method

Use the same six archived starts and original measurements at HBP. All later HBP controls are already known, so this is exploratory. Leave December and January reserved forecast observations untouched. Use the independently named DWR CLC instrument at 37.8298, −121.5574, about 350 m from the mapped gate junction. No HBP observation enters any prediction. Retain only the 25 hourly CLC readings strictly preceding the earlier issues, per quantity. Record CDEC source, times, checksums and flags. Require at least 18 usable paired hours. A historical download can contain revisions and cannot establish real-time availability.

Calculate the mean of simultaneous observed minus modeled conductance or temperature over the preceding 25 hours. Average the same three supplying channels using the physical volume means. Calculate a second offset using admitted water over the preceding hour as weights so the gate-open water matters more. Require at least six positive-weight hours and 80 percent of known inbound volume in valid observations. Verify that the historical initialization did not use CLC stations.

First add the unweighted discrepancy to future direct supply at the intake, preserving every forecast fluctuation. Second, propagate the entering discrepancy through one fully mixed active volume. Third, pass it through two equal mixed volumes in sequence. Test the latter two with both inlet estimates, retaining the corresponding direct controls. Start the anomaly at zero 25 hours before issue. Carry it through the archived positive gate inflows with changing forebay volume. To compare the corrected paths against both candidate and control, apply the storage anomaly to the modeled forebay and retain the uncorrected adjacent-channel and pool forecasts unchanged.

For the two storage responses, treat the perturbation as a passive diagnostic tracer. Use a finite-volume balance over each interval, splitting the measured volume change equally between stages, logging any reverse interstage transfer and checking tracer closure and bounds. Retain the unchanged downstream transit and flag unsupported or physically impossible concentrations. Compare on exact paired hours and both eligible HBP locations. Use the same six-start direction tests with at least four starts and both seasons represented. Log all arms and explain gains and failures. No operating-model change may follow directly from these already examined dates.

## Measured

Independent pre-issue CLC coverage, modeled gate exposure, source discrepancy, pump travel support, anomaly bounds and conservation, six starts and both quantity comparisons at HBP.

## Results

Registered after the independent seasonal replay and before requesting CLC concentrations. CLC station metadata confirms both hourly sensor IDs. HBP scores for the uncorrected controls are known.

The 25-hour inlet difference added directly to the three-channel supply lowered conductance RMS from 111.61 to 65.12 µS/cm at Banks over 1,948 hours. It won five starts and 66 of 82 daily blocks. Mean signed error dropped from +71.62 to +9.71. The 3 September error increased from 34.01 to 50.80.

One and two mixed stages gave 79.70 and 84.62 µS/cm. Their unit tracers closed to better than one part per billion. The volume estimates lacked enough admitting hours for 2 November and used 1,635 paired hours.

The direct correction lowered temperature RMS from 1.965 to 1.845 °C but raised fall error from 1.973 to 2.020. No one method passed both variables at both locations. The separate baseline study found worse performance against holding steady.

## Physics

Tidal gates admit water intermittently at one end of Clifton Court Forebay. Banks withdraws water through a separate channel on the opposite side. A pulse crossing storage can disperse and arrive later. A local sensor may also preferentially see previously retained water while gates are closed. Use it as a check on source water with explicit limits on that interpretation.

## Prediction

The strong fall overestimate at Banks should be smaller if an inlet error is carried forward. A volume-limited response should be less prone to a false early step than an immediate correction. If the inlet trajectory alone explains too little, inspect pumping and upstream transport before drawing a conclusion about the forebay.

## Decision

Withhold all changes to the solver. Check conductance separately with a new locked issue. Investigate drift after day one and whether the inlet observation represents admitted water.

## Limitations

CLC is close to the gate, not a guaranteed upstream concentration or a representative reservoir concentration. The passive correction does not dynamically change flow or thermal exchange. The six development starts measure retrospective sensitivity only.

## Reproduction

Reproduce the paired archives first. Preserve the original CLC and HBP observation vintages.

Follow tools/validation/canal_banks_gate_20261231/README.md for exact source receipts, commands and limits.

## Record history

- 2026-12-31 · Registered direct, one-stage and two-stage transport, with time and flow weighting, before consulting the CLC measurements.
- 2026-12-31 · Finished all inlet branches, same-hour comparisons and mixture tests. The results remain exploratory on these dates.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-banks-gate-memory-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-banks-gate-memory-20261231.json)
