# Sturgeon 2.1.2 · December 27, 2026

[Release downloads](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v2.1.2) · [Nine regional reports](https://tripofisch.com/sturgeon/) · [Lab notebook](lab-notebook/README.md) · [Previous release](release-2.1.1.md)

This patch brings the public maps, reports and research record together. Each region shows measurements, comparisons where the sites and times match, and remaining gaps. A replay using observed inputs answers a different question from a forecast issued before those observations existed. Missing comparisons are marked N/A.

Five regions have at least one measured series reaching day 14 in the checked archive. Gauge errors vary by river, quantity and day. The available evidence cannot establish two-week skill for every region or predict a catch. The fish examples distinguish habitat, fish passage and reported encounters.

The [release check](../tools/validation/release_212_20261227/README.md) covers the new versioned card, preservation of previous studies and the deployment checks. The viewer requests its own release file. Previously issued forecasts keep the version and values they carried at publication.

## December 26–27, 2026 · changes since 2.1.1

The [channel and timing checks](../tools/validation/scorecard_20261225/twentieth/)
covered ten loops and eight field publishers. The Atchafalaya changes include
the [high-flow fork](../tools/validation/scorecard_20261225/twentythird/)
and [Morganza](../tools/validation/scorecard_20261225/twentysecond/).
The map now displays Sturgeon in the Delta. DSM2 remains a comparison,
warm-up and boundary source. Both calculations use the same corrected main
channel for the Montezuma gauge.

The [development record](https://tripofisch.com/sturgeon/release-notes/#post-211)
compares all seven salt configurations on the same 23,192 pairs. They cover
the Railroad Cut split, marsh mixing, returning salt, connected starts,
Grizzly Bay and the Old River approach. The [issued record](../tools/validation/forecast_horizons/README.md)
checks actual predictions over days 1–14. The [reconstruction audit](quality/experiment-audit-20261227.md)
lists the experiments, evidence and open questions. These changes were first
published under the 2.1.1 label.

## December 27, 2026 · fish habitat reports

The [field and reader checks](../tools/validation/humboldt_habitat_20261227/README.md)
found that the Bay fish report read the DSM2 comparison. It now requests
Sturgeon's own output and identifies missing fields by reach. A missing
habitat estimate on an open day gives a null `bite_score` and
`habitat_unavailable` state in new reports. Numeric zeros, closures
and protections keep their meanings. Previously issued files keep their
original values. Neither tested temperature shortcut qualified for use
in Humboldt Bay. These changes leave habitat weights unchanged.

## December 27, 2026 · tidal salinity correction

The [nine-region audit and paired tests](../tools/validation/network_salt_units_20261227/README.md)
identified incorrect salt units in Humboldt Bay, the Bosporus and the
Mississippi–Atchafalaya network. Earlier tidal salinities there were
much too low and are unreliable for habitat analysis. The correction
converts fixed salinities to chloride on entry and retains 32-bit
salinity in those three map files. It reproduced the same flows and
depths on the historical drivers. The assumed inlet values still need
checks against measurements. Previous issues remain archived as sent.

## December 27, 2026 · weather-driven freshwater

The [river input checks](../tools/validation/network_weather_20261227/README.md)
found six rivers at zero flow. The Golden Horn now reads the runoff
that Sturgeon already calculates from rainfall. The value is modelled
and its agreement with actual flow remains unknown. The five Venice
changes affected barrier operations and stayed out of the release.
The earlier files remain available exactly as issued.
