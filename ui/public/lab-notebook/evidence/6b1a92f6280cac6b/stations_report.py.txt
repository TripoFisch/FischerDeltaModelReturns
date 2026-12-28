"""Readable station view of the registered adaptive-flow guard scores."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DATES = ('sep03','oct03','nov02','nov19')
RIVER = ['Old R at Bacon Island','Middle R at Middle River','San Joaquin R at Prisoners Point',
         'San Joaquin R at Antioch','San Joaquin R at Jersey Point','Sacramento R at Emmaton',
         'Sacramento R at Port Chicago','Sacramento R at Collinsville']
NAMES = {'OH4':'Old River at Highway 4','VCU':'Victoria Canal near Byron',
         'FFFC1':'First Mallard','RYEC1':'Second Mallard'}


def table(events, area, names, band):
    result = ['| Gauge | Sep 3 | Oct 3 | Nov 2 | Nov 19 | Lower error |',
              '| --- | ---: | ---: | ---: | ---: | ---: |']
    wins = total = 0
    for key in names:
        label = NAMES.get(key,key.replace(' R at ', ' River at '))
        cells = []
        w = n = 0
        for date in DATES:
            if area not in events[date]:
                cells.append('—')
                continue
            data = events[date][area]['scores'][key][band]
            count = data['n']
            if not count:
                cells.append('No pairs')
                continue
            a = data['updated']['rms']
            b = data.get('hold',{}).get('rms')
            good = b is not None and data['eligible']
            n += int(good)
            w += int(good and a < b)
            mark = '**' if good and a < b else ''
            digits = 3 if area=='marsh' else 1
            hold = f'{b:.{digits}f}' if b is not None else 'N/A'
            cells.append(f'{mark}{a:.{digits}f}{mark} / {hold} ({count:,})')
        wins += w
        total += n
        result.append('| '+label+' | '+' | '.join(cells)+f' | {w} of {n} |')
    result.append(f'\nSturgeon had lower error in {wins} of {total} supported comparisons.\n')
    return '\n'.join(result)


def report():
    events = json.loads((HERE/'adaptive-scores.json').read_bytes())['events']
    result=['# Where does the repaired model beat holding the last reading?', '',
        'These are internal 2026 historical runs on the repaired water handoff. Each cell shows Sturgeon / holding the last reading (number of matched observations). Numbers are root mean square errors. Smaller is better. Bold marks a Sturgeon win using the unrounded scores. Comparisons require at least 24 measurements and a reading in the six hours through issue. N/A means the hold was unavailable. A dash means no run.', '',
        'The first three starts use later boundary information. November 19 has fewer measurements and only 20 hours on day 14. These runs test the local Old River and reserve updates separately. They do not reproduce an issued forecast. No same-clock DSM2 forecast was available. The counts describe this sample, with no weighting by station density or claim of statistical independence.', '']
    for band, title in [('0-336','Whole period'),('0-48','First two days'),('312-336','Day 14')]:
        result.extend(['## '+title,'','### Eight independent river gauges (µS/cm)','',
                       table(events,'river',RIVER,band),
                       '### River gauges used for initialization when both were available (µS/cm)','',
                       table(events,'river',['OH4','VCU'],band),
                       '### Reserve salinity (PSU). Only First Mallard supplied the start.','',
                       table(events,'marsh',['FFFC1','RYEC1'],band)])
    return '\n'.join(result)


if __name__ == '__main__':
    file = HERE/'station-checks.md'
    if '--check' in sys.argv:
        assert report() == file.read_text()
    else:
        file.write_text(report())

