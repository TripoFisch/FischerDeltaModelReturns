# Does the Golden Horn work on its own through a storm and a forecast gap?

Registered 27 December 2026 UTC on d69ad29fce422a1f01d8dda2f08b080d84a97fee.
The [joint replay](paired.json) failed its Venice gate test. Do not
release the combined intervention. The Golden Horn has no mobile barrier
and the one routed flow passed that check. Its comparison history was
dry. Test this region separately through the proposed shipped
configuration, the complete original paired simulation and additional
water inputs. Change no hydrology elsewhere.

## Frozen controls and acceptance

In the Bosporus tidal network connect only halic-head to the existing
eyupsultan_halic discharge and forecast. Document its weather-derived
status in model notes and reject contradictory simultaneous rain routing.
Require a single flow entry, stable junction, unchanged sea forcing and
no other source edits. Use the same [archive](paired.md) and digest.
Run the real native candidate through every Bosporus acceptance check
in the earlier test and require identical saved results. Publish
only the modelled status, never a label suggesting a gauged input.

Exercise the entire earlier contiguous set of tagged hourly historical
runoff in that archive, before the first simulation start on 16 December
at 00 UTC. Exclude hours outside measured archive support. Require at
least seven full days, positive finite inputs and a peak at least twice
the declared 3.2 m³/s base flow to qualify as a storm. Use a separate
dry case and a flow pulse if the earlier archive is dry, reporting
failure to qualify for historical storm support. Use constant synthetic
sea levels only to test the input path in this pre-period. Compare each
120-second forcing step against an independent interpolation of the
input and its theta weighting within 1e-7 m³/s. No comparisons of water
levels or forecast errors on synthetic inputs.

Run all 48 hours of the archived extension through the same driver at
the frozen join, once with full coverage, once without the forecast
and once ending the forecast after 12 hours. Record when the model
holds a discharge. Require that it use all available supplied future
values strictly after the last historical time and report any held
tail. A missing discharge history or a gap exceeding 72 hours must
fail visibly. Verify that earlier times cannot be overwritten by a
forecast overlapping the join. This is an engineering check. The
result must remain distinct from storm or fish prediction skill. A
pass supports the existing modelled freshwater input in this region
only, conditional on regressions, release guards and Linux CI.
