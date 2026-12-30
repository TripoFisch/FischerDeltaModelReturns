# Uncertainty behind the apparent plateau gain

The frozen step detector from the preceding study worked on its original one-hour observation delay. Removing a single forecast date or changing the data age could reverse the longer improvement. The short gains were consistently stronger at two gauges. This is a retrospective comparison to the most recent receiving measurement under the same input stress. It cannot establish what forecasts a provider issued.

| Site | First-day gain across 12 clock and instrument settings | First-day gain leaving out each date | Full gain across settings |
| --- | ---: | ---: | ---: |
| Vernalis | 17.72% to 59.49% | 39.09% to 61.37% | 1.13% to 4.56% |
| Ripon | 28.14% to 57.84% | 52.34% to 59.92% | 0.56% to 31.46% |
| Colusa | −7.50% to 29.51% | −106.56% to 25.31% | −83.10% to 6.44% |

The six-hour reporting case worsened the four-site 14-day score by 8.26%. Omitting November 2 also reversed the original 1.05% gain to a 0.44% loss. Omitting October 18 made the other nine sites' first-day score worse by 2.88%. Only three of twelve age and measurement panels, including the original, and two of seven date-deletion panels cleared the original screening rule. The required margin of more than 1% at three primary stations was also missed.

The age-six and age-twelve panels lacked enough training history at Freeport on November 19. The age-24 panel also lacked Verona on that date. Missing cases remain flagged in results.json. All available forecast balances closed to within 6.3 parts in a quadrillion. Each deleted-date test uses six original starts at all fifteen locations. Their histories are not independent replications.

## Interpreting the gauge stress

Let h be the held prediction, p the trial and y the recorded outlet. The squared error advantage is (h − y)² − (p − y)². Changing y by an amount d changes the advantage by exactly 2(p − h)d. The independent threshold field divides absolute total advantage by twice the sum of absolute products (p − h)y. The coherent threshold instead uses the absolute sum of those products. A null threshold means that perturbation has no effect. Neither bound is a measured instrument tolerance.

At the nominal clock, individually adverse reference errors up to about 8.7% at Vernalis and 6.3% at Ripon would be needed to erase the first-day advantage. A 5% stress was enough to make several smaller results, including Gridley and Marysville, ambiguous. These calculations fix the paired predictions. Separate runs with high_input and low_input also scaled the incoming and receiving instruments in opposite directions before generating the forecasts.

## Reproduction

Use the [preceding setup](../budget216_duration_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
N=$V/budget216_stress_20261230
export PYTHONPATH="$PWD/$N:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$N/check_challenge.py"
python -B "$N/challenge.py" "$REF" "$OUT/stress.json"
cmp "$N/results.json" "$OUT/stress.json"
~~~
