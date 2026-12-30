# How wide is the water in an optical pixel?

Registered 2026-12-30T17:07:44.303858+00:00 on the 2.1.5 research tree.

Can measured hydraulic geometry on the actual channel line place the visible water more accurately than a binary channel or an all-dry flood shelf?

Carry the six-variant channel separation check from the previous reach study onto the native 10 m grid shifted 5 m east and north. Require all original cells touched by a sensor pixel to belong to the stable footprint. Compare the full reach, a strip within 100 metres of the named centreline, and its section downstream of the stored model start. Retain the nearest 100 m downstream segment separately, as it matches the survey offset class. Reject masks if the station is outside the frame or the other river overlaps.

Use the exact geometry of the named canal and a 2 m regular lattice inside each 10 m pixel. Predict open water when at least 13 of 25 points fall inside the line buffer. Compare the mapped hydrographic polygon and binary connected terrain. First force widths using the unmodified channel fitter trained on the 27 earlier near-gauge visits. Keep the fitted law as reference and the earlier descriptive joined alternative as a control. Separately compare widths obtained from measured stage, a rectangular median width, survey widths clipped to the mapped footprint, the exact map without a width fit and the direct power law. Report any cases outside the field support and never force a channel to be wet at zero flow.

Use the original connected-terrain prediction and earlier calibrated contact mask as separate broad flood controls. Do not subtract wet pixels to make a budget. Compare a separate narrow-channel fill only where the stage-supported ribbon actually intersects the mapped canal. No free hand shifting, aligning to observed water or fitting to later imagery. Stress a ten-metre shift in each direction and a subcell phase. Check ties and inferred shoreline on a synthetic straight and curved reach.

Require paired area and shape scores for both 10 m green versus near infrared and green versus coarser shortwave infrared. Report the coarse delivered water class separately. Require lower total error and increased intersection over union against static water and stage on the common comparison, no larger false-wet or missed-wet rates than the width-law control and no regression at high flow. Report cases where zero predicted water makes precision undefined. Keep only independently supported improvements.

The inner optical sample is not a direct flow cross section. Reflected light varies with vegetation, mixed banks, suspended sediment and atmosphere. No operational hydraulic settings are changed.
