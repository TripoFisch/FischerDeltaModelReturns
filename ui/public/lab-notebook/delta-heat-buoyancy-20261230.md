# Does the air above the water help explain the large error at Rio Vista?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-buoyancy-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Accounting for buoyancy changed the September 18 temperature error at Rio Vista by about 0.003°C. Across six thermometers the calculation was slightly worse.

## Question

Does accounting for buoyancy in the exchange of heat and moisture between water and air narrow forecast errors, especially where forecast weather has a large effect?

## Method

Reproduce the corrected warmup temperatures and use the same archived weather at seven previously opened starts. Change only the turbulent bulk transfer term after issue. Leave radiation, flow, temperature of arriving water and the other exchange law unchanged.

Estimate the buoyancy of saturated air near the water relative to the overlying air using temperature and humidity. Test extra exchange in unstable air, reduced exchange in stable air and the combined rule. Run all 21 simulations.

## Measured

Compare root mean square temperature errors at the same 50,954 valid quarters. Weight each site equally within each start, then average the starts equally. Compare holding on 50,345 common measurements. Six forecasts reach 334 hours and the last reaches 332.

## Results

Without buoyancy the corrected forecast scored 0.81269°C. The combined rule scored 0.81505°C, stronger mixing alone 0.81506°C and suppression alone 0.81269°C. The combined rule improved two of seven starts and two of six station means.

At Rio Vista on September 18, the original weather fallback had 0.221°C error. The corrected archived weather calculation had 0.509°C. Adding buoyancy gave 0.506°C. The two alternatives gave 0.506 and 0.510°C. The improvement was small compared with the weather-related loss.

On the holding comparison the combined rule scored 0.818°C, the unmodified corrected forecast 0.816°C and holding 0.847°C. The largest relative heat budget error was below four parts per billion.

## Physics

Accounting for moist air buoyancy in one exchange component did not explain the large September difference. These small changes do not rule out local meteorology or errors in other sources of heat.

## Prediction

No variant met the complete transfer requirements. The suppression-only case improved five dates but changed the overall mean by less than one millionth of a degree.

## Decision

Leave the exchange calculation unchanged. Compare independent heat measurements and inflow temperatures before changing the atmospheric law.

## Limitations

This is an experimental exchange scale with no direct measurement of air turbulence. It uses the forecast wind convention with an assumed two-metre vertical distance. It cannot establish whether local wind and humidity are representative.

These seven starts informed earlier development. The weather cycle preceded issue but thermometer records were retrieved later. Temperatures at one sensor can differ from a channel average.

## Reproduction

Run verify_public.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered buoyancy, enhancement-only and suppression-only runs and safeguards before simulating.
- 2026-12-30 · Ran all variants. Earlier warmups and control scores reproduced and the heat ledger closed. Declined the exchange change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-buoyancy-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-buoyancy-20261230.json)
