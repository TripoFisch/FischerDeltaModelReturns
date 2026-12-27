# Sturgeon 2.1.2 release check

[Protocol and frozen baselines](protocol.md) · [Release notes](../../../docs/release-2.1.2.md) · [Packages and final verification](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v2.1.2)

On December 27, 2026 UTC, the viewer passed 62 tests and the Svelte check
with no diagnostics. The site passed 36 tests and seven deployment and
report checks. Chrome and Edge each opened nine local regional summaries,
including 224 forecast-day rows, 72 station ranges and six fish examples.
The release file equals the December 26 revision d card apart from its
version label. The source manifests agree. The local Windows account
could not exercise directory symlinks. Require the Linux check before use.

Reproduce from the model tag and the website tag `sturgeon-v2.1.2`.
Run `npm ci`, `npm test` and `npm run check` in the model's `ui` folder
after building WebAssembly as described in the runner guide. Run
`python -m pytest python/tests/test_runner_releases.py python/tests/test_lab_notebook.py`
and `python -I tools/lab_notebook.py --check` from the model root.
From the website's `site` folder run `node build.mjs` and
`node --test *.test.mjs`. In `scripts` run
`python -m unittest test_deploy test_sturgeon_report`.
Open each region at `/sturgeon/#section-bakeoff-release` in both browsers.
Check that the fish examples expand, the date tables contain all leads
and the links to the notebook resolve after publishing the notebook.

The first field report check preceded generation of this new notebook
page and flagged its link. Repeat the check after rendering. Compare
`tools/validation/observations_cards_20261227/check_fish.py SITE OUTPUT`
with the original evidence, allowing the count of notebook links to change.

The release candidate can proceed to packaging. This is a delivery
decision only. The existing experiments govern every model setting.
The owner requested a single installation on the runner. After live
verification remove obsolete runner copies and staging files, preserving
data and the GitHub archives. Build, deployment and cleanup depend on
the exact commit. Use the verification receipt attached to the release
for those results, including any deviations.
