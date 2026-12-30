# Do date and processing changes move the apparent water?

Registered 2026-12-30T17:02:36.743192+00:00 on the 2.1.5 research tree.

Which Sentinel-2 products can support physical reflectance and the same measurement time?

Check the public level 2A product metadata on one archived acquisition of each processing revision, and again on every selected product before using its image. Require a quantification factor of 10,000. Accept the documented common additive adjustment only when green, near infrared and shortwave infrared all have it. Earlier baselines below version four can use multiplicative scaling. Set aside later examples without explicit offsets. Show the exact effect of a common adjustment on the sign of a green-to-infrared contrast.

Determine the tile sensing time from granule metadata. Compare the catalogue start time and the fixed UTC minus eight versus seasonal Pacific clocks. Keep the chosen stage matched to the tile only, including the recorded rejection of unbracketed input. Check station units, blank flags and interpolation bounds. Do not draw an inference from a switched discharge group when the two clocks agree on stage.

Read only a small cloud-optimized window around the established study grid. Check spectral resolution, scene alignment, CRS, no-data handling and the effect of the 10 m grid phase. Preserve the 20 m water-class and shortwave-infrared labels as coarse labels, even if copied to smaller analysis cells. Do not interpolate reflectance across a boundary without identifying it.

Report source coverage, omitted revisions, clock sensitivity and any inconsistent scale or adjustment. Invalidate any selected record whose individual spectral convention differs from its processing-version example. Record source digests and clear support.

A product convention cannot establish true water content. The reported time is for a granule, not the exact scan time of each pixel. Paired optical labels share atmospheric corrections.
