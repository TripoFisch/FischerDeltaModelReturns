# Which open Woodland events have a measurable flood margin?

Registered 2026-12-30T15:45:15.967371+00:00 on the 2.1.5 research tree.

Can Landsat 8 and 9 provide time-matched inundation measurements to test transfer independently of the New Hope imagery?

Fetch small open Landsat 8 and 9 Collection 2 image windows for the 38 public catalog records in January through May of 2017, 2019 and 2023. Require the same 181 by 181 grid as the earlier Woodland study and use its central 66 by 100 pixels. Exclude fill, dilated cloud, cirrus, cloud, shadow and snow. Require 65 percent usable on this footprint. Repeat with a two-pixel cloud buffer.

Keep the delivered water flag separate from visible reflectance. For the secondary diagnostic acquire green, shortwave infrared and saturation flags only for scenes passing the first mask. Use physical reflectances between zero and one with positive sum, no saturation. Water means green greater than shortwave infrared. Report disagreement, retained area, sensor, acquisition UTC and measured stage support. No supervised threshold.

No performance claims in this check. Freeze candidates, footprints, source masks and metrics for geometry in a subsequent record before comparison. Do not use scenes without current gauge support to estimate a height.

Report all accepted and missing dates, never fill clouds as dry ground. To proceed with a transferred mechanism require at least two stage-supported winters and eight usable images. Hydro-flattened channel and seasonality remain explicit controls.

These are later sensors and years in a separate floodway. They support independent optical comparisons rather than a forecast claim. Nearby levees, bridges and water controls may not represent conditions at New Hope.
