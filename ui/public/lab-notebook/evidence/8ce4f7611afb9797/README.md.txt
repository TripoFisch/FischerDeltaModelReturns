# What an angler can learn from the scorecard

We published six regional examples of real fish evidence on the
[public scorecard](https://tripofisch.com/sturgeon/#fish-evidence)
on December 27, 2026 UTC. All nine regional reports describe their
habitat limits. The score for an issued 14-day catch forecast remains
N/A. Only the Bay–Delta had enough information to give a rating
for a target species. Ratings describe habitat suitability.

## What readers can compare

The [reporting study](protocol.md) held water measurements, issue clocks
and competitors fixed. We compared [the earlier website](https://github.com/TripoFisch/tripofischwebpage/commit/c725b10fb10b10c727d65b773b061cea6220a522)
with [the published update](https://github.com/TripoFisch/tripofischwebpage/commit/8cd6c2659eb5f5b7b21a18905dae0998d57e729a).
The evidence comes from Sturgeon revision `c0992092dba56e9cf40cfc0ba4414fa82eaa43da`.
The new examples are historical checks.

* [Hudson and Raritan boat interviews](../hudson_bass_20261227/README.md)
  recorded striped bass on 438 of 1,017 qualifying trips. The earlier
  seasonal pattern suggested 246. Applying a constant earlier rate
  gave 248. Both underpredicted encounters in 2021–25.
* [Seattle sockeye passage](../ballard_passage_20261227/README.md)
  uses estimated numbers passing the locks. The 16 two-week totals
  averaged 5,132 fish of absolute error with recent counts and a
  three-day reporting delay. Holding the last count gave 8,741.
  The week-two check failed in 2017 and the newer publication series
  did not match the annual records closely enough.
* [Red drum in Lake Borgne](../red_drum_20261227/README.md)
  appeared in nine of 1,649 trawls. All six sites were beyond the
  modeled channels. No angler success or calendar score follows.
* [The regional thermometer check](../auburn_temperature_20261227/README.md)
  found useful readings at 31 of 32 requested stations. A separate
  [Morgan City replay](../morgan_heat_20261227/README.md) found
  weather and recent water readings helpful on average with two
  hours of reporting delay. It also lost to holding the last reading
  in July through September. The published range on day 14 describes
  the middle 80% of past errors, not a confidence interval.

Earlier Columbia, Bay–Delta and Humboldt Bay comparisons remained
on the page. Their observation types and denominators are different.

## Verification and limits

The [measurement checks](check_fish.py) traced the published numbers,
46 distinct notebook links and both sets of water scores to the
[archived evidence](evidence.json). The website built and all 35
JavaScript checks passed. The first local deployment test could not
push to the temporary Git repository in the sandbox. All seven Python
checks passed on repeating the test outside it. The metadata and
structured data matched the prior build. Only the two scorecard
source and test files and the generated home page in HTML and
Markdown changed.

Chrome and Edge each opened all nine cards before and after publication.
Both verified six links to fish examples, 278 station and short-term
rows, 224 day rows and 72 station histories. The fish section fit
both 1,480 and 390 pixel layouts. Each browser opened the published
New York, Ballard, Lake Borgne, Morgan City and thermometer studies.
The public article, metadata and Markdown matched the build. We
also checked the release notes, a Delta evidence file, the site's
home page and its two crawler information files. We did not test
comprehension with readers.

## Reproduction

In the website repository at the linked revision, run
`node build.mjs` and `node --test *.test.mjs` under `site`.
In `scripts` run `python -m unittest test_deploy test_sturgeon_report`.
From this directory in the model repository run
`python check_fish.py PATH_TO_WEBSITE_SITE new-evidence.json`.
Compare the new file with `evidence.json`. Use the website's `site`
directory containing `dist`. Live content can change after this review.
