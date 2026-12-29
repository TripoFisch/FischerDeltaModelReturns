# Do documented temperature changes in the upstream branch reach lower gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-downstream-direct-20261229.html) · Bringing a documented inlet change down the Feather · 2026-12-29 · completed

The direct low-flow path improved the lower-river error modestly.

## Question

Does routing the three-day limited inlet change through measured shares improve the earlier forecast at the release and downstream?

## Method

Primary study. Transfer the three-day limited change ending at the published deadline through the low-flow branch's measured daily share. Keep its earlier thermal attenuation. Apply half that outlet change at each later station. Compare a seven-day ramp, the objective itself, a sharp step, measured hatchery share alone and a reversed control.

## Measured

Require lower FTA and equal-station Feather daily and day-14 root mean square errors versus the earlier pulse forecast in both 2024 and 2026. Eight-site pooled error cannot rise, no site may worsen over 0.05°C. No additional missed or false daily departures from the existing two temperature windows under nominal and ±0.3°C target shifts. Preserve unfavorable episodes. Passing supports another research transfer only.

## Results

Daily error for the lower Feather fell from 0.828 to 0.809°C and 0.995 to 0.969°C. Day-14 error fell from 0.903 to 0.862°C and 1.085 to 1.038°C.

Applying only the hatchery flow portion gave 0.826 and 0.992°C daily. Reversing the correction worsened daily error to 0.854 and 1.024°C. Seven disjoint windows gave small losses for the proposed direct path.

## Physics

A temperature change supplied to the whole low-flow branch has a larger effect than the smaller hatchery discharge alone.

## Prediction

The main temperature and warning checks passed. The gains depended on which starts were included.

## Decision

Keep the route as an alternative in independent tests.

## Limitations

Transfer the public DWR operating scenario through observed flow fractions to three lower Feather stations. Weather forecast and 96 overlapping launches per summer as previously archived. The upstream and lower data have been examined. Actual withdrawal temperature, pumping and route-specific travel times are unknown. No new measured outcome, 2025, operational update or access to later water as an input.

Later summers have been studied previously. Temperature in the reservoir supply, mixing along the two paths and actual operating instructions are not observed here. Historical gains do not establish forecast skill on unseen years.

## Reproduction

Run python -B verify_final.py public, then the numerical checks in reproduce.md using the original public archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-downstream-direct-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-downstream-direct-20261229.json)
