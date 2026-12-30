# Do the error bars and the selected comparison agree?

[Question and checks](plan.md) · [Earlier calculation](before.json) · [Revised calculation](after.json) · [Two browser controls](browser.json) · [Four tidal archives](tidal.json)

The station calendar correctly showed a skill of 0.5 for a forecast error of 2 against an original estimate with error 4. The bar beside that score showed 1, the error of holding the last reading. Adding an unrelated station with no original estimate also changed the displayed forecast error to 51 while leaving the score unchanged. The original model can be an outside provider or an uncorrected Sturgeon estimate. These tests make no claim about performance against another model.

The same comparison now supplies both bars, counts and the legend. Station days without the selected comparison still contribute raw model error. They contribute nothing to that skill or its sample count. The runner computes skill on matched readings but retains a separate model error for all readings. If only six of 24 matched the baseline, show the six-reading skill and withhold separate error bars for that subset. With multiple stations the numbers are medians of their scores and errors, so dividing the two median errors need not give the median skill.

In an offline Chromium session a synthetic New York example exercised both comparisons. An archive with only DSM2 records showed an explicit gap for Sturgeon until the reader chose DSM2. Existing four-region tidal fixtures retained their daily cells and counts without manufactured baselines. An initial development edit lost the date key during transfer. The station tests flagged it before the browser check and we repeated all checks after restoring the key.

## Reproduce

Use Node with TypeScript stripping. The probe reads compact synthetic rows and the actual source label. To reproduce the earlier result, give it the root of a checkout at f3ad3be56. It needs only the review data module and English text from that tree.

```sh
D=tools/validation/forecast_pairing_20261230
node --experimental-strip-types "$D/check.mjs" . | cmp "$D/after.json" -
node --experimental-strip-types --test ui/src/ui/review/{pairs,tidal,scorecard}.test.ts
```

For the browser checks build the local test viewer into SCR/dist, using the [regional calendar procedure](../score_coverage_20261230/review.py). Set SHELL_BIN to the Chromium headless shell. Run the following from the repository root with Playwright installed. Network requests are intercepted. Results include the browser version.

```sh
python "$D/browser.py"
python tools/validation/score_coverage_20261230/review.py
```

The regional check also requires the four archived report fixtures in SCR/demo and the local scorecard file in CARD. No server is updated. The tests change neither stored forecast values nor the model.
