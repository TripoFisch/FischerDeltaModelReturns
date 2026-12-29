# Which channel did the field crew measure?

A single station and time can conceal several real USGS observations. Each of the 21 collisions in this eight-year archive names a different set of channels under one measurement number. Reversing their order changes the fitted area at Yolo Bypass by up to 30.2% at the tested flows. Treating the first or last channel as the whole river needs physical justification.

## What the survey records show

- The [USGS channel survey archive](../bay_channel_surveys_20261229/README.md) contains 2,066 unique records at 30 reporting stations across the Bay–Delta watershed. They cover 1,623 visits and 2,036 measurement groups. A station and time alone would keep 2,036 rows, hiding 30. The 21 groups with simultaneous components include 14 pairs, five trios and two sets of four. Eleven vary in reported survey offset and one includes opposing flows.
- Crews can also make several measurements in a single visit. The 176 visits with an appreciable time span range up to 302 minutes. Two visits include flows in both directions. A visit, measurement and individual channel need separate identities.
- A gauge pin describes one reference point at each station. All 30 stations have records with several distinct signed survey offsets. At Wheatland, Bear River measurements span 457 m around that point. At Newman a section was reported 1,219 m upstream of a marker only 382 m from the previous registered gauge along the model. The largest Stanislaus offset is 79,248 m downstream. This demands a source check before any section is moved.
- The displayed digits can plausibly account for 36 of 39 cases where speed times area disagrees with discharge by over 5%. They cannot explain the broader shape errors. Of 507 comparable 2023–24 sections, 234 still missed area by a factor above 1.10 after allowing for displayed precision. Even a generous 5% allowance on both measured flow and area leaves 139 over that factor.

## Did a different fit help?

All fits below use the measured discharge at the later visit. The error is the root mean square of the natural log of the area ratio, with equal station weight. Lower is better. The last two columns show the typical absolute area error as a percentage. Both years had already been studied.

| Earlier evidence used to estimate area | 2023 | 2024 | 2023 typical | 2024 typical |
| --- | ---: | ---: | ---: | ---: |
| Existing geometry law | 0.2969 | 0.3617 | 12.90% | 12.33% |
| Same law with reverse ingestion order | 0.3009 | 0.3655 | 12.90% | 13.75% |
| Only single-channel measurements | 0.3019 | 0.3444 | 14.59% | 14.15% |
| Equal weight per visit | 0.3046 | 0.3482 | 15.81% | 14.59% |
| Shared flow slope across likely survey locations | 0.2961 | 0.3374 | 14.41% | 14.57% |
| Recency weighting selected on 2021–22 | 0.3538 | 0.3485 | 12.65% | 11.90% |

The location mixture helped extreme errors and reduced width and depth log errors in both years. Its typical area error increased both times. The earlier selection still failed to transfer. At Freeport a signed tidal model preserved nonzero cross sections through slack flow but lost on forward flows in 2024 and had no later reverse measurements for testing.

## Decision

Keep the original model. Retain the isolated, lossless store as a research reference and require an independently reported whole-measurement discharge before adding simultaneous channels. Verify the actual channel paths and station offsets against dated mapping. No field record, deployment or production database changed.

See [the comparison rules](design.md), [methods and limitations](methods.md), [the reproduction guide](reproduce.md) and [the integrity ledger](receipts.json). The comparisons address hydraulic geometry at a known flow. They establish neither forecast skill nor a win over DSM2.
