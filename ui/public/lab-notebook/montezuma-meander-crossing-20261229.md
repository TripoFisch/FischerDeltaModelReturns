# Do overbank currents change how much energy a meander loses?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-meander-crossing-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Pressure across a bend helps explain when an overbank loss becomes important, but a rapid switch creates an unrealistic rating near the lip.

## Question

Can pressure, velocity head or impact as water crosses the bend explain why a turn penalty helped only above the bank?

## Method

Use the same five series and roughness, change the mechanism for loss as water spreads onto the floodplain, and check continuity through first overtopping.

## Measured

Discharge in physical experiments, changes with sinuosity, transition at bankfull and net energy use.

## Results

Waiting for water to extend across the estimated surface tilt kept British in-bank error at 9.81% and gave 3.44% above the bank. This cut the equal-series British mean from 9.61% for a single section to 6.63%. The American mean fell from 20.13% to 8.04%.

The same rule recovered only 44–49% of the observed American spread between the least and most winding channels. On a fine stage scan it reduced discharge as stage rose by up to 17.9% in the British layout and 38.8% in the American layouts.

The slower hydrostatic transitions remained monotone. Their British errors of 13.82–17.08% exceeded the single-section estimate. None of nine alternatives passed all ten sensitivity settings.

## Physics

A tractable overbank model needs to couple the two streams without making more water suddenly convey less. These experiments do not establish what happens at the unresolved first few millimetres of flooding.

## Prediction

Laboratory discharge only. The discharge targets were known from the earlier experiment. No field case used these rules.

## Decision

Reject these switches as general steady rating rules. Keep the measured transitions and the failure of the fast switches with the evidence. No production change.

## Limitations

All target flows were seen in earlier work. The observations do not resolve first overtopping continuously.

## Reproduction

From the same directory run python -Bu meander_crossing.py. It checks the earlier controls and reads the same hash-checked observations. The two trial columns distinguish material and depth tests from changes to the turning or impact law.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed nine alternatives and the denser stage scan. The best reference errors did not survive physical checks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-meander-crossing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-meander-crossing-20261229.json)
