# Fish and habitat on the regional scorecards

The [reporting plan](protocol.md) keeps the original station data,
comparison rules and error ranges fixed. This check covers the public
scorecard and release notes. It changes no model inputs or predictions.
It measures what the web pages show. It cannot establish how well a
first-time reader understands them.

## What the numbers mean

At the December 27 check, the Bay–Delta was the only region with a
numeric rating for an open target species. Eight regions issued habitat
reports. A protected-species screen, a closure, a zero score and missing
water inputs mean different things. The [report study](../humboldt_habitat_20261227/README.md)
identifies the source fields. The Rhine–Meuse has no fishing report.

The regional cards link to habitat reports where available. The public
comparison keeps a catch forecast at N/A. Its headline evidence is
about the timing and location of actual fish. Each comparison has
a different denominator.

* [Oregon Chinook](../buoy10_20261227/README.md) counts encounters per
  unit of reported effort, including released fish. We compare months
  within each year because reported trips and sampled anglers differ.
* [Bonneville](../bonneville_20261227/README.md) compares the halfway
  day in April and May against adult counts. Its historical baseline
  uses prior years only. The check covers 2020–25.
* [Striped bass](../striped_bass_20261227/README.md) uses survey
  operations with a large fish and keeps two sampling programs
  separate. Local detections cannot describe the whole estuary.
* [Humboldt](../humboldt_habitat_20261227/README.md) counts breaches.
  A sturgeon may breach more than once. A seasonal peak does not
  establish a measured catch rate.

## Checks on the public pages

Website [c725b10](https://github.com/TripoFisch/tripofischwebpage/commit/c725b10fb10b10c727d65b773b061cea6220a522)
keeps the scores byte-identical between the two repositories. The
scorecards explain the missing direct match for three rivers. The
Columbia has no issued Sturgeon temperature at Longview in the check.
NOAA's Passaic and Green River forecasts had different issue times.
Neither a longer forecast nor a historical reconstruction wins
a comparison between the published forecasts.

The [evidence check](verify_card.py) identified an old broken ice study
link during the release-note check. The river page had the same link.
Both now point to C23, which contains the reported result. The repeat
check verified all 41 distinct experiment page links on the scorecard
and release notes against the published inventory. All 34 website tests
and seven deployment and reporting tests passed. The latter required
temporary local Git operations outside the restricted workspace.
Only six built files were deployed, allowing both HTML and Markdown
for the scorecard, release notes and river article.

In Chrome and Edge, both the local and public versions displayed
nine regional cards, 278 map and short-term results, 224 forecast
day rows and 72 station range tables. The new fish section was visible
in both browsers. The public Markdown response also contained the
survey findings. The river link correction followed the local browser
run. The live checks followed deployment.

## Reproduction

Build the website at the revision above with `node build.mjs` and run
`node --test *.test.mjs` from its site directory. From this study folder,
run `python verify_card.py PATH_TO_BUILT_SITE_DIRECTORY`, pointing to
the website's `site` folder. The output should match the [recorded
numbers](evidence.json) using model source `cbefe667bea525a1cdcd551303cfdfd1941287a6`.
Browser checks for the regional reports are [recorded separately](../field_release_20261227/README.md).
The desktop inspection of the home page used a 1480 by 984 pixel
viewport. Open every region and its station tables, then check the
fish section, the Bay daily link and release notes.
