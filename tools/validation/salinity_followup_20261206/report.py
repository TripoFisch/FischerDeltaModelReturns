"""Render tables and a descriptive figure from already audited saved results."""
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
COHORTS = ['supplemental_preorigin_primary_s6', 'original_store_capture']
NAMES = ['free', 'once_initialized', 'native_cadence', 'persistence', 'previous_24h_repeat', 'preceding_25h_mean']
LABELS = ['Free', 'Once initialized', 'Native cadence', 'Persistence', '24-hour repeat', '25-hour mean']


def load(path):
    return json.loads((ROOT / path).read_bytes())


def utc(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime('%H:%M')


def row(label, count, scores):
    return '| ' + ' | '.join([label, str(count), *[f"{scores[n]['mae']:.2f}" for n in NAMES]]) + ' |'


def table_header():
    return ['| Support | Pairs | Free | Once initialized | Native cadence | Persistence | 24-hour repeat | 25-hour mean |', '|---|---:|---:|---:|---:|---:|---:|---:|']


def main():
    evidence = ROOT / 'evidence/interpretation'
    evidence.mkdir(exist_ok=True)
    captures = {hour: {c: load(f'evidence/inputs/20261206T{hour}/attempt-001/{c}.json') for c in COHORTS} for hour in [12, 13]}
    comparison = load('evidence/results/20261206T11-20261206T13/comparison.json')
    lines = [
        '# Frozen salinity forecast: actual T12 and T13 arrivals', '',
        'The 24-hour repeat baseline remains best on the latest common support. '
        'At the 13:00 UTC cutoff, supplemental MAE is 250.40 µS/cm for repeat, '
        '570.36 for free, 597.03 for native cadence and 613.09 for once initialized. '
        'These are descriptive errors over a day-one prefix, not a 14-day skill result.', '',
        'This completed round audits observations captured by the installed timer at 12:05 and 13:05 UTC. '
        'Forecast origin remains December 6, 03:00 UTC. The selection protocol was frozen before new-score inspection; '
        'the earlier operational T12 completion/counts were already known and that exposure is disclosed. '
        'No provider request, forecast refit, reinitialization, new prediction or promotion occurred.', '',
        '## Latest common support', '',
        'MAE in µS/cm. Each row uses exactly the same station/time mask for all six predictors. '
        'The original baseline capture and the supplemental pre-origin capture remain separate cohorts.', '',
        *table_header(),
    ]
    for hour in [12, 13]:
        for cohort in COHORTS:
            panels = captures[hour][cohort]['panels']
            for group in (['all', 'western', 'interior'] if cohort == COHORTS[0] else ['all']):
                p = next(p for p in panels if p['group'] == group and p['lead'] == 'all')
                label = f'T{hour} supplemental {group}' if cohort == COHORTS[0] else f'T{hour} original ANH only'
                lines.append(row(label, p['pairs'], p['scores']))
    lines += ['', 'The original cohort has no western common support. All three simple baselines beat all three physical branches '
              'on the T13 interior panel. On the supplemental aggregate, initialization and native cadence have MAE harms '
              'of +42.73 and +26.67 µS/cm relative to free. Native and free agree to displayed precision on the original ANH '
              'cohort; they remain distinct frozen prediction arrays. Tiny positive numerical differences are retained, not filtered.', '',
              '## Fixed T11 support versus added observations', '',
              'All 223 supplemental and 27 original T11 pairs remain present with unchanged accepted values. Their scores '
              'are unchanged. Thus the change in aggregate errors is entirely a support-expansion effect, not a forecast improvement '
              'or an observation-value revision. The following table separates the added pairs.', '', *table_header()]
    plot_rows = []
    for cohort in COHORTS:
        for part, label in [('fixed_intersection', 'Fixed T11'), ('additions', 'Added by T13'), ('new_full', 'Full T13')]:
            p = comparison['versions'][cohort]['panels'][part]['all']
            lines.append(row(('Supplemental ' if cohort == COHORTS[0] else 'Original ANH ') + label, p['pairs'], p['scores']))
            for name in NAMES:
                plot_rows.append({'cohort': cohort, 'partition': part, 'pairs': p['pairs'], 'predictor': name, 'mae_uS_cm': p['scores'][name]['mae']})
    lines += ['', '| Comparison | Cohort | Retained | Added | Delayed at old cutoff | Newly elapsed | Lost | Accepted-value revisions |',
              '|---|---|---:|---:|---:|---:|---:|---:|']
    for before, after in [(11, 12), (11, 13), (12, 13)]:
        c = load(f'evidence/results/20261206T{before}-20261206T{after}/comparison.json')
        for cohort in COHORTS:
            v = c['versions'][cohort]
            p = v['panels']
            counts = [p[k]['all']['pairs'] for k in ['fixed_intersection', 'additions', 'previous_sites:already_elapsed', 'previous_sites:newly_elapsed', 'lost']]
            lines.append('| ' + ' | '.join([f'T{before} to T{after}', 'Supplemental' if cohort == COHORTS[0] else 'Original ANH', *map(str, counts), str(v['accepted_value_revisions_on_intersection'])]) + ' |')
    lines += ['', 'No newly represented station is added in either capture. Every delayed/newly elapsed and lost/revised partition '
              'also retains every site, west/interior and lead panel, including empty panels. Raw provider flags and duplicate/revision '
              'records remain in each captured response and normalized QA output.', '',
              '## Station support and missing windows', '',
              'All accepted target times begin at 03:15 UTC. Latest accepted target times extend to 12:45 UTC. '
              'The T13 cutoff includes 40 elapsed target times × 8 stations = 320 opportunities: 284 accepted, 36 missing. '
              'T12 has 256 accepted of 288 opportunities. Missing does not mean zero salinity.', '',
              '| Station | T12 supplemental pairs | T13 supplemental pairs | Latest accepted UTC | T13 elapsed missing | T13 original common pairs |',
              '|---|---:|---:|---|---:|---:|']
    for site, support in captures[13][COHORTS[0]]['station_support'].items():
        old = captures[12][COHORTS[0]]['station_support'][site]
        orig = captures[13][COHORTS[1]]['station_support'][site]
        lines.append(f"| {site} | {old['n']} | {support['n']} | {utc(support['last'])} | {40-support['n']} | {orig['n']} |")
    lines += ['', 'PPT still ends at 08:00 UTC; its 20 targets from 08:15 through 13:00 are unavailable. '
              'Exact contiguous missing-observation, missing-common-support and baseline/prediction-unavailable windows are retained '
              'for every station and cohort. At T13, 1,228 future target times remain unelapsed and are excluded. '
              'No qualifying daily means exist; days 2–14 and later grouped lead panels are empty. Storm classification remains unavailable '
              'rather than being selected after seeing scores.', '',
              '## Harms, verification and provenance', '',
              'T12 retains all 126 original and 360 supplemental harm rows; T13 retains all 126 original and 363 supplemental rows. '
              'Rows overlap across station, region and lead groupings and are not independent events. A harm is the original scorer’s '
              'strictly positive MAE difference for its declared branch/control pair. Existing v2 independent auditing checks finite scalar '
              'metrics to the frozen tolerances, then validates exact published positive-row membership and magnitudes; bounded summation '
              'ties are recorded explicitly. No harm threshold, metric, forecast or baseline was changed.', '',
              'The independent replay passes 147,025 scalar checks: full raw QA/score audits of T11 plus the two new captures, three '
              'fixed/previous-vintage comparisons, all missing windows, and 11,880 additional partition × site/region × lead panels. '
              'Largest existing comparison arithmetic difference is 2.91e-11; largest new partition metric difference is 9.10e-13. '
              'The new partition audit uses scalar arithmetic and independently reconstructs support sets; full raw audits first validate '
              'the accepted observation arrays and common masks.', '',
              'The protocol was frozen locally at 13:15:34 UTC, followed by the read-only snapshot. Source/input freeze was recorded locally '
              'at 13:23:19 UTC before local launch at 13:23:41 UTC. Compute receipt clocks are retained separately; host clocks are not '
              'assumed synchronized. The bounded systemd job succeeded in 1.150 seconds with 30.2 MB peak memory, one numerical thread, '
              '1 CPU / 3 GiB / 0 swap limits, under the shared 8 CPU / 22 GiB / 0 swap slice.', '',
              'The first local portable replay failed because its reader expected a different artifact filename. The executed source and '
              'results remain unchanged; a separately named reader uses the actual retained filename. The failed stdout/stderr, original '
              'reader, corrected reader manifest and successful replay are retained. This was a packaging error, not a numerical discrepancy.', '',
              'Frozen prediction SHA-256: `ecc85b3998c408212a811301c0065efac1f691ec21ec98b63bfe0d3b35924e19`. '
              'Frozen supplemental baseline SHA-256: `f7f406362e4d92b5faf03e3d9ebf6053995707eb5192faa42a8a9c2d10a22af8`. '
              'The original station operators, initial states, pre-origin boundary rule and input availability receipts are reused by exact '
              'hash through the prior published archive; none is estimated from these new observations.', '',
              '## Limits and decision', '',
              'This is a retrospective arrival audit of a previously issued prospective forecast. The observations are temporally and '
              'spatially correlated, and the supplemental cohort is not the original stored-baseline cohort. The 317-hour forecast ends '
              'December 19 at 08:00 UTC, preserving the previously disclosed 19-hour shortfall from 336 hours. '
              'Issue [267](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/267) tracks the future coverage contract; '
              'this frozen forecast is not extended. No significance claim, 14-day skill claim or promotion follows from this prefix.', '',
              'See [README.md](README.md) for the exact offline command and four-file portable download closure.', '']
    (ROOT / 'RESULTS.md').write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    with (evidence / 'fixed-and-added-support.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(plot_rows[0]))
        writer.writeheader()
        writer.writerows(plot_rows)
    fig, axes = plt.subplots(2, 1, figsize=(11, 8), constrained_layout=True)
    colors = ['#555b66', '#d18b2c', '#286b86']
    for ax, cohort, title in zip(axes, COHORTS, ['Supplemental pre-origin baselines — eight stations', 'Original stored baselines — ANH only']):
        for j, part in enumerate(['fixed_intersection', 'additions', 'new_full']):
            rows = [r for r in plot_rows if r['cohort'] == cohort and r['partition'] == part]
            label = ['Fixed T11', 'Added by T13', 'Full T13'][j] + f" (n={rows[0]['pairs']})"
            ax.bar(np.arange(6)+(j-1)*0.25, [r['mae_uS_cm'] for r in rows], width=0.24, label=label, color=colors[j])
        ax.set_xticks(np.arange(6), ['Free', 'Once\ninitialized', 'Native\ncadence', 'Persistence', '24-hour\nrepeat', '25-hour\nmean'])
        ax.set_ylabel('MAE (µS/cm)')
        ax.set_title(title, loc='left')
        ax.legend(fontsize=9, loc='upper right')
        ax.grid(axis='y', alpha=0.2)
        ax.set_axisbelow(True)
    fig.suptitle('Frozen forecast: fixed support stays unchanged as new observations arrive\nT13 cutoff: December 6, 13:00 UTC; forecast origin: 03:00 UTC', fontsize=13)
    fig.savefig(evidence / 'fixed-and-added-support.png', dpi=160)
    plt.close(fig)
    receipt = {'scope': 'Descriptive rendering of already audited results; no recomputation or selection of scores',
               'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'input_sha256': hashlib.sha256((ROOT / 'evidence/results/20261206T11-20261206T13/comparison.json').read_bytes()).hexdigest(),
               'files': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in [evidence / 'fixed-and-added-support.csv', evidence / 'fixed-and-added-support.png', ROOT / 'RESULTS.md']}}
    (evidence / 'render-receipt.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
