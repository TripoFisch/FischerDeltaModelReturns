# Could a return tide explain the November water levels?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-intake-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Allowing a return tide substantially improved the November pressure difference across Tom Paine’s intake. It also increased salt error near Tracy by up to a third.

## Question

Does the pressure history before launch support two-way exchange at the Tom Paine intake?

## Method

Check both instruments on fixed pre-launch windows. Only in a separate replay allow flow back through the existing openings at full or half of their inward coefficient.

## Measured

Regional and local historical stage, conductance, gate flow direction, volume, stability and uncertainty under different pressure windows.

## Results

The pre-issue rule used 72 hours of paired levels ending six hours before launch. It indicated possible two-way flow for August 19, October 3 and November 19. A 0.05 ft relative elevation change made August uncertain. November 2 did not trigger. The separate forced November 2 run therefore contributed no change to the regional policy scores.

On November 2 the pressure difference error fell from 0.811 ft to 0.340 ft with the original coefficient in both directions and to 0.292 ft at half return capacity. Tom Paine conductivity error rose from 438.42 to 461.92 and 454.72 µS/cm respectively. On November 19 the pressure errors were 0.572, 0.248 and 0.215 ft. No Tom Paine conductivity reading was available in that original issue.

The full return model reversed 53 and 45 times on the November runs. Both had a subdivided interval, so we withheld integrated volumes for those windows. No outward flow occurred in August. October 3 had 22 reversals and about 115,089 m³ outward, yet pressure error rose from 0.424 to 0.447 ft. Using the surveyed side of the inside sensor preserved the signs of the comparisons.

Over 233 pairs, conductivity error rose from 433.925 to 433.969 or 433.960 µS/cm. Both alternatives retained 14 of 21 wins against DSM2 QUAL and 96 of 231 versus holding steady. At Old River near Tracy on November 19, days 3–5 error rose 33.4% at full and 26.9% at half return capacity.

## Physics

A return tide can account for much of the November pressure response. The pre-issue pressure proxy also activated in October, when it made the comparison worse. Neither the historical agency assumptions nor the sensor pair identifies the actual 2026 gate settings.

## Prediction

Both alternatives failed the salt comparison despite a better pressure difference during the November events. The conditional pre-issue policy did not improve mean field performance.

## Decision

Reject operational activation from this proxy. Preserve the pressure diagnostic, the November 2 nontriggered test and the Tracy salt veto. Seek independent opening histories and paired pressure measurements.

## Limitations

No measured gate log. Inlet stage sites and modeled nodes are separated. The pressure criteria are hypotheses, and a common tidal signal also has other explanations.

## Reproduction

Run tp_intake_sources.py and tp_intake_pressure.py first. Run tp_intake.py with each November date and the two other triggered dates for intref, intfull and inthalf in that order. Run tp_response.py tp-intake-stage nov02,nov19,aug19,oct03 intref intfull inthalf. Then run tp_benchmark.py tp-intake intfull inthalf. Ineligible cases use their unchanged original trajectories.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Before changing any dynamics, the clock assertion found that November 19 uses a 172 h prelaunch period and a 332 h verification period. Read the original extra 48 five-minute inputs and verify the other 6,000 samples exactly. The other five starts have 168 h prelaunch and 336 h verification. No timestamp shift.
- 2026-12-29 · Completed the two inlet responses and separate pre-issue activation test. Pressure gains alone did not justify changing the intake.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-intake-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-intake-20261229.json)
