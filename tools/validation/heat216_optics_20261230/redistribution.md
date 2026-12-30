# Does distributing a fixed solar budget across bends beat a uniform water surface?

Registered 2026-12-30T16:04:20.182727+00:00.

Can a model preserve the integrated shortwave forcing for each day while resolving higher midday absorption and contrasts in channel exposure?

Simply subtracting losses cooled the western gauges but increased errors inland. Incoming irradiance is estimated from clouds, not measured over each reach. If its net daily level already includes some average reflection and bank shelter, subtracting those terms again shifts the total. Fixing the total separately identifies differences in timing and exposure. This sensitivity does not estimate local irradiance.

Run the exact same seven direct replays. Use the frozen [Fresnel reflection](reflection.md), [DWR bearing](shadow.md), cloud fraction and 2 m bank scenario. Attenuate only the beam at a shaded surface. The primary uses one common multiplier per UTC day chosen to conserve the modeled absorbed daylight energy summed over the wet area and time at the control value. Include the partial days, using only the archived forecasts and simulated wet areas. Leave unresolved bearings unshaded. Keep all night increments zero. A timing-only comparator preserves daily totals separately within every channel. A total-only comparator applies both losses without normalization. Check nonnegative absorbed energy, conservation within 1e-9 of incoming energy per normalized day, coverage, and the changes in mean and spatial energy exchange. The normalized scenarios allow the implied incoming solar energy to vary with the multiplier, so absorbed values can exceed the original local beam. They cannot establish a correction in absolute energy. Require the primary to beat both comparators at channel and station in addition to shared gates. Do not optimize a weight, a solar clock or a station group.

See [shared controls and decision criteria](design.md).
