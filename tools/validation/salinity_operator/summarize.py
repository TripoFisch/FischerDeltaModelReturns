"""Create readable summaries from completed, independently audited experiments."""
import argparse
import json
from pathlib import Path


def main(root, out):
    all_results = {name: json.loads((root/name/'results.json').read_text()) for name in ('delta', 'delta-cycle')}
    summary = {}
    for lane, results in all_results.items():
        summary[lane] = {}
        for case, event in results['events'].items():
            panels = {}
            for name, panel in event['panels'].items():
                stations = {}
                for station, row in panel['stations'].items():
                    stations[station] = {'common_samples': row['common_samples'], 'daily': row['daily'],
                        'quarter_hour': {k: {field: v.get(field) for field in ('n','mae','rmse','bias','centered_rmse')} for k,v in row['branches'].items()},
                        'tidal': {k: {field: v['tidal'].get(field) for field in ('interpretable','amplitude_ratio','peak_lag_hours_model_late_positive')} for k,v in row['branches'].items()}}
                panels[name] = {'all_stations': panel['all_stations'], 'regions': panel['regions'],
                    'stations': stations, 'contrasts': [{k: v for k, v in c.items() if k != 'daily_changes'} for c in panel['contrasts']]}
            summary[lane][case] = {'panels': panels, 'budgets': {k: {field: value for field,value in v.items() if field not in ('analysis','analysis_window_check')} for k,v in event['budgets'].items()}, 'parity': event['parity']}
    (out/'summary.json').write_text(json.dumps(summary, indent=2)+'\n')
    rows = []
    rows += ['# Station sampling and initialization: six conditional salinity cases', '',
        'Once-at-origin initialization substantially reduces aggregate error in five of six cases and improves 37 of 48 station-event daily MAEs. It worsens 11, including large western-station harms. Three pre-origin analyses improve only three aggregates against once, and worsen the other three. Neither shorter localization nor endpoint-cell innovations supplies a general cure. The production defaults remain unchanged.', '',
        'These are reused or previously exposed historical cases with known future forcing, latest-revised observations, old depth-averaged geometry, prescribed land and the old frozen Martinez boundary. The four October–November cases have been repeatedly studied. September 3 has an earlier conditional-study launch; September 18 overlaps a September 17 diagnostic and the period may also appear in rolling assimilation. None is untouched, as-issued or probabilistic forecast validation.', '',
        'The first plan fixed five physical states (free; legacy or endpoint-cell analysis, each at 10 km or 5 km) and two output operators. The separate cycling plan fixed the existing 10 km setting and analyses at origin−48 h, origin−24 h and origin before the first factorial scores were read. Every analysis uses only the given gauges through its time; all eight target series and locations are excluded. No setting was selected from target performance.', '',
        '## Aggregate and week-two results', '',
        'Daily MAE is the absolute error of accepted station-day means, in µS/cm. At least 48/96 shared quarter-hours are required. These tables use the model-only common mask and the existing legacy output operator. A lower value is better. Three analyses means cycling at the fixed existing 10 km setting.', '',
        '| Case | Free | Once 10 km | Once 5 km | Three analyses 10 km | Week two free | Week two once | Week two cycling |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for case, event in all_results['delta']['events'].items():
        p = event['panels']['models']; cy = all_results['delta-cycle']['events'][case]['panels']['models']
        def daily(panel, branch): return panel['all_stations'][branch]['daily_mean']['mae']
        def week2(panel, branch):
            e = [abs(d['means'][branch]-d['observed']) for s in panel['stations'].values() for d in s['days'][7:] if d['accepted']]
            return sum(e)/len(e)
        values = [daily(p,'free_legacy'),daily(p,'once_legacy_10km_legacy'),daily(p,'once_legacy_5km_legacy'),daily(cy,'cycled_legacy_10km_legacy'),
            week2(p,'free_legacy'),week2(p,'once_legacy_10km_legacy'),week2(cy,'cycled_legacy_10km_legacy')]
        rows.append('| '+case+' | '+' | '.join(f'{v:.3f}' for v in values)+' |')
    rows += ['', 'The once-at-origin improvement persists into days 8–14 in five cases, but the storm week-two MAE increases from 453.270 to 488.643 µS/cm; cycling raises it to 497.558. Relative daily MAE improves in all six once-initialized cases, including the storm, illustrating how fresh stations and salty western stations weight different objectives. Absolute errors and every local harm remain visible.', '',
        '## Simple controls on their own shared support', '',
        'The following panel additionally requires all three causal controls. Its mask differs from the preceding table. Persistence uses the last reading at/before origin no older than one hour; the preceding 25-hour mean requires at least half its samples; the prior 24-hour pattern repeats the 96 slots ending at origin. These use pre-origin target data, so they are strong site-specific forecast controls, while model assimilation excludes these targets.', '',
        '| Case | Free | Once 10 km | Cycling 10 km | Persistence | Preceding 25 h mean | Prior 24 h repeat |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for case, event in all_results['delta']['events'].items():
        a = event['panels']['causal_baselines']['all_stations']; b = all_results['delta-cycle']['events'][case]['panels']['causal_baselines']['all_stations']
        vals = [a['free_legacy'],a['once_legacy_10km_legacy'],b['cycled_legacy_10km_legacy'],a['persistence'],a['preceding_25h_mean'],a['previous_24h_repeat']]
        rows.append('| '+case+' | '+' | '.join(f"{v['daily_mean']['mae']:.3f}" for v in vals)+' |')
    rows += ['', 'All three simple controls beat once/cycled initialization in the first four windows. Once beats all three in November 2 and the storm; cycling loses that November advantage and narrowly loses to the prior-day repeat in the storm. Better than the uninitialized solver is therefore an insufficient acceptance standard.', '',
        '## Sampling, spatial influence and tidal behavior', '',
        'The explicit API preserves old three-item stations and default Transport.at interpolation. A channel_cell samples the finite-volume mean containing the coordinate; junction samples the mixed endpoint and requires an exact endpoint. Pools have an explicit pool_mean. The driver and assimilation use the same selected operator. Existing interior interpolation and station coordinates are unchanged in this experiment.', '',
        'Changing only output sampling modifies free-run aggregate daily MAE by about 0.17–4.47 µS/cm, much less than initialization. It materially changes some Emmaton quarter-hour/tidal diagnostics without changing physical state. Endpoint-cell innovations at fixed 10 km alter aggregate daily MAE by less than 0.5 µS/cm. The 5 km sensitivity improves two aggregate absolute scores against 10 km and worsens four; it is not a generally superior localization.', '',
        '| Case | Emmaton free M2 amplitude ratio, junction | Free ratio, channel end cell | Once 10 km ratio, junction | Once peak lag h (negative = early) |',
        '|---|---:|---:|---:|---:|']
    for case,e in all_results['delta']['events'].items():
        s=e['panels']['models']['stations']['Sacramento R at Emmaton']['branches']
        vals=[s[k]['tidal']['amplitude_ratio'] for k in ('free_legacy','free_channel_end','once_legacy_10km_legacy')]
        vals.append(s['once_legacy_10km_legacy']['tidal']['peak_lag_hours_model_late_positive'])
        rows.append('| '+case+' | '+' | '.join(f'{v:.3f}' for v in vals)+' |')
    rows += ['', 'The M2 diagnostic fits one fixed basis with a trend and 24-hour terms, on shared timestamps. It is descriptive and does not alter predictions. Both operator representations retain substantial amplitude/phase error. A channel-cell mean is not automatically an instrument-equivalent reading or the moving parcel sampled by raw DSM2 QUAL; this comparison cannot identify the residual as hydraulic, dispersion or layering error by itself.', '',
        '## All station-event daily harms', '',
        'Each change below is candidate minus comparator in µS/cm; positive means harm. The full archive also retains all daily, lead-regime and flow-regime scores, both output operators, both analysis operators and every declared contrast.', '',
        '| Case | Station | Once 10 km minus free | Once 5 km minus once 10 km | Cycling minus once 10 km |',
        '|---|---|---:|---:|---:|']
    for case,e in all_results['delta']['events'].items():
        cy=all_results['delta-cycle']['events'][case]['panels']['models']['stations']
        for station,s in e['panels']['models']['stations'].items():
            d=s['daily']; f=d['free_legacy']['daily_mean']['mae']; a=d['once_legacy_10km_legacy']['daily_mean']['mae']
            b=d['once_legacy_5km_legacy']['daily_mean']['mae']; c=cy[station]['daily']['cycled_legacy_10km_legacy']['daily_mean']['mae']
            rows.append(f'| {case} | {station} | {a-f:+.3f} | {b-a:+.3f} | {c-a:+.3f} |')
    rows += ['', 'Port Chicago worsens under once initialization in five cases, by approximately 102–354 µS/cm. October 18 Collinsville worsens by 415.5 µS/cm. In the storm, Port Chicago, Collinsville, Antioch and Jersey Point worsen. Cycling additionally worsens November 2 Collinsville by 150.4, Emmaton by 54.9 and Antioch by 100.5 µS/cm relative to once. These are substantive limitations, not roundoff.', '',
        '## Physical validity, reproducibility and decision', '',
        'Every established free and once-10 km control reproduces the earlier traces exactly. Cycling rebuilds the same water arrays and free-origin digest and reruns the once control exactly. All physical outputs are complete, finite and nonnegative; no candidate missingness removes observations. The maximum normalized inventory residual is 1.6434e−9, below the fixed 1e−6 gate. Separate analysis increments are recorded as EC-volume proxies, not kg of salt. No direct basin analysis is applied; basin concentrations change only through physical exchange.', '',
        'Cycling analysis additions and origin inventory differences are distinct: in September 3 the three updates sum to −655.784 billion EC·m³, while the net origin difference is −666.356 billion after intervening physical exchange. In November 2 they are +312.312 and +227.748 billion. These changes are explicitly accounted, not described as conservative physical salt production or destruction.', '',
        'An independent NumPy audit imports no research metrics and checks saved masks, quarter-hour/regime errors, accepted daily means, regional aggregates, all declared station/day harms and analysis ledgers: 118,090 checks for the factorial and 109,498 for cycling passed. Each includes 1,104 station-branch-panel rows and 15,410 accepted daily branch rows. Tidal-fit arithmetic is not independently reimplemented in that audit; a separate read-only peer review found no material causality or attribution blocker.', '',
        'Factorial event CPU totals 944.594 s and cycling 984.373 s; six simultaneous jobs were capped at one CPU and 1.5 GiB each with zero swap. Maximum reported process peak was 1.1 GiB. Source f2 and cycling f3 are frozen separately from postprocessing and later hardening. Full hashes, failed preflights, source bytes, arrays, masks and receipts are in the evidence archive.', '',
        'The first native preflight exposed an existing isolated-pool dtype defect before any event ran. A subsequent separate hardening patch fixes float accumulation when a pool has external fluxes but no channel openings and adds analytical mass tests. It also validates explicit configured station distances before legacy clamping. The actual-native focused suite passes 134 tests. Broad test collection lacked optional pyproj for an unrelated runoff test; there is no full Python-suite claim. These hardening edits were not retroactively inserted into the scored f2/f3 histories.', '',
        'Retain the explicit operator API and correctness fixes, keeping defaults. Do not promote shorter localization or cycling from these results. The next scientific comparison should use the improved Martinez boundary with a physically justified state/observation representation, preserve all western and storm harms, and distinguish tidal transport from sampling before changing mixing coefficients. The strong simple baselines and a future availability-controlled test remain required for a credible 14-day claim.', '']
    (out/'RESULTS.md').write_text('\n'.join(rows),encoding='utf-8')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parent)
    args=parser.parse_args();main(args.root,args.out)
