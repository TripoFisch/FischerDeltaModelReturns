# Is the open water separate from the low-flow path?

Registered 2026-12-30T16:49:46.620675+00:00 on the 2.1.5 research tree.

Which mapped water bodies explain the 25 later images, and can a persistent pool be displayed without claiming it carries channel flow?

Inspect the individual names and feature classes of mapped water polygons, centreline and wetland features within the earlier grid. Report scores separately inside 30, 100 and 300 m distance bands from the mapped Tule Canal. Do not move a branch or count a mapped polygon as hydraulically connected.

Fit an occurrence-only mask from pre-2020 images with flow below 50 cubic metres per second. Require a water vote on strictly more than half the clear dates with at least three observations per pixel. Compare daily counting with each separate year given equal influence. Include a stricter variant requiring at least 75 percent occurrence, a variant supported by a mapped hydrographic polygon and a variant using only the mapped surface-water wetland class. Preserve the earlier fixed poses and barriers. Fit only on QA, then compare both satellite labels and their cloud-buffered agreement on the previously evaluated low-flow scenes.

For the purely mapped alternatives use USGS water bodies, mapped freshwater pond or riverine wetlands, and intersection of those two definitions. Also compare a seasonal display retaining the measured connected-stage prediction wherever it was positive. Such display estimates do not create exchange or storage, even when drawn over a separate marsh.

Require less pooled error, higher water IoU and higher balanced accuracy than both existing terrain and static water, gains remaining after removing the best total gain and no seasonal regression in each test. Check 2023 low flows on the earlier federal stage record separately with no fitting. Only consider an occurrence overlay if it passes both periods and all metrics. Report overlap with the actual canal separately.

The 2020 to 2022 scenes have already been examined. A successful display mask can still conceal mistakes in the flow model. Wet vegetation can be mistaken for dry land and fixed polygons can miss managed marshes.
