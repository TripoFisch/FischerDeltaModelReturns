# Rotterdam selection before validation

Freeze `bed-drag-wide`. It had the lower deep peak MAE of the two passing trials over 196 tides. Keep all 60 original comparisons, assess both new periods once, and retain mid if it fails.

* Peak MAE fell from 1,132 to 1,048 mg/L and mean bias changed from −1,107 to −1,018 mg/L. Timing MAE fell from 120.36 to 115.61 minutes.
* August 2023 improved from 870 to 765 mg/L and March 2025 from 1,251 to 1,050 mg/L. All 26 peaks still fell short. Across all 15 periods 171 of 196 peaks fell short.
* Pooled RMSE fell to 555, 640, 716 and 509 mg/L for upper, middle, deep and deep minus upper. The alternative bed-rich-wide averaged 1,058 mg/L peak error and 113 minutes of timing error.
* The selected method continues only the excess of the lower measured gradient over the upper one, tapering to zero slope over 4.5 m, capped at the largest deep inlet measurement so far. It uses a 440 m dispersion length and a depth-dependent friction velocity in the mixing closure.
