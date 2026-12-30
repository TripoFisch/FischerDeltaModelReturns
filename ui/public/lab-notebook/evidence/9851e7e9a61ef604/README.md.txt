# The crest rule is sensitive to when a forecast starts

The [prior turning-point calculation](../budget216_curvature_20261230/README.md) was checked on all 12 original daily activations. Those dates and hours are excluded from the new scores. Moving each issue by six, twelve or eighteen hours provided 273 one-day windows per inlet. Of these 271 had at least one complete future 25-hour target at Freeport and 273 had measured Vernalis targets. Nearby windows overlap and cover the same storms.

## Matched first-day error

All results are RMSE in m³/s. The lengths refer to the history used by the switch, split into four blocks. No observation after the reporting cutoff selected a branch.

| Station | Held | Fixed travel | Prior 12 hours | Prior 24 hours | Prior 48 hours |
| --- | ---: | ---: | ---: | ---: | ---: |
| Freeport | 23.65 | 16.08 | 15.77 | 16.41 | 15.34 |
| Vernalis | 6.47 | 6.09 | 6.30 | 6.13 | 6.09 |

The original 24-hour fit switched only twice at Freeport. The issue six hours into the November 19 panel worsened from 62.87 to 82.21 m³/s. Its other switch, on the American River, improved 3.81 to 3.30. The fitted daily improvement did not carry over to the other issue hours.

## Two other clocks

The short version improved one Freeport case sharply, from 51.16 to 1.78. At Vernalis it helped six and hurt 22. The two-day fit improved two Freeport cases. Its apparent Freeport gain vanished completely when the November 19 panel was set aside. It helped five Vernalis cases and hurt six. None passed the broader screens. No hydraulic estimate fell back and the maximum relative continuity residual was below 3 × 10⁻¹⁴.

The fixed estimate remains the useful comparator for subsequent work. Neither the selected date nor a different history length justifies replacing it. Original measured scores, full clock and branch activations, and ordinary hold sensitivities remain in the evidence.

## Reproduction

Use the [preceding setup](../budget216_curvature_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BY=$V/budget216_hours_20261230
export PYTHONPATH="$PWD/$BY:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BY/check_hours.py"
python -B "$BY/shifted_hours.py" "$REF" "$OUT/hours.json"
cmp "$BY/results.json" "$OUT/hours.json"
~~~
