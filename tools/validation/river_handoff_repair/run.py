"""Bounded, input-driven Feather tail comparison; never a mouth skill score."""
from __future__ import annotations

from dataclasses import asdict
import gzip
import hashlib
import json
from pathlib import Path
import resource
import sys
import time

import numpy as np

from fdmr_plugins.river_routing import model
from fdmr_plugins.river_routing.channel import ChannelShape
from fdmr_runner.region import load_region
from fdmr_runner.river_handoffs import tributary_inflows


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def on_grid(curve, times):
    """Strict native bracketing, retaining invalid knots and maximum gaps."""
    t = np.asarray(curve['times'], dtype=float)
    q = np.asarray([np.nan if x is None else x for x in curve['values']])
    out = np.full(len(times), np.nan)
    for i, target in enumerate(times):
        j = int(np.searchsorted(t, target))
        if j < len(t) and t[j] == target:
            out[i] = q[j]
        elif 0 < j < len(t) and t[j] - t[j - 1] <= curve['max_gap_s']:
            f = (target - t[j - 1]) / (t[j] - t[j - 1])
            out[i] = q[j - 1] * (1 - f) + q[j] * f
    out[out < 0] = np.nan
    return out


def fitted(station):
    rows = np.asarray(station['measurements'], dtype=float)
    x, y = np.log(rows[:, 1]), np.log(rows[:, 2])
    dx, dy = x - x.mean(), y - y.mean()
    b = float(np.sum(dx * dy) / np.sum(dx * dx))
    a = float(np.exp(y.mean() - b * x.mean()))
    return ChannelShape(a, b, 1., 0., 0., 0., len(rows))


def wave_to_end(length, shape, q):
    els = model.elements_for(length)
    records = [model.GaugeRecord(0, shape, q)]
    return model._waves(els, records, [list(q)], [1.], [1.])[3][-1]


def main(root):
    started, cpu = time.monotonic(), time.process_time()
    source = root / 'source'
    output = root / 'results'
    output.mkdir(exist_ok=False)
    p = source / 'tools/validation/river_handoff_repair'
    data = json.loads(gzip.decompress((p / 'prepared.json.gz').read_bytes()))
    assert digest(p / 'prepared.json.gz') == 'b9eef0f02166b34dbbaf1ed11366af16edabf737c4f8c625b5496b355e4fa36b'
    measurement = json.loads((p / 'tributary_measurements.json').read_text())
    shapes = {k: fitted(measurement['stations'][k]) for k in ('gridley_historical', 'bear')}
    region_dir = source / 'regions/sf-bay-delta'
    region = load_region(region_dir)
    geo = json.loads((region_dir / 'feather.json').read_text())
    bear_geo = json.loads((region_dir / 'bear.json').read_text())
    # Use the publication's existing nearest-vertex join without changing geometry.
    from fdmr_runner.publish import centreline_join
    last = max(geo['gauges_m'].values())
    length = geo['model_length_m'] - last
    bear_length = bear_geo['model_length_m']
    join = centreline_join(region_dir, 'bear', 'feather') - last
    result = {'schema': 1, 'classification': 'input-driven sensitivity; no independent mouth skill score',
              'plan_sha256': digest(p / 'plan.json'), 'old_shapes': {k: asdict(v) for k, v in shapes.items()},
              'tail_length_m': length, 'bear_length_m': bear_length, 'join_below_fsb_m': join,
              'periods': {}, 'blocks': []}
    for period, curves in data['periods'].items():
        a, b = curves['feather_below_yuba'], curves['bear']
        begin = int(np.ceil(max(a['times'][0], b['times'][0]) / 900) * 900)
        end = int(np.floor(min(a['times'][-1], b['times'][-1]) / 900) * 900)
        times = np.arange(begin, end + 1, 900)
        fsb, bear = on_grid(a, times), on_grid(b, times)
        supported = np.isfinite(fsb) & np.isfinite(bear)
        borders = np.diff(np.r_[False, supported, False].astype(int))
        spans = list(zip(np.flatnonzero(borders == 1), np.flatnonzero(borders == -1)))
        result['periods'][period] = {'grid_samples': len(times), 'supported_samples': int(supported.sum()),
                                     'unsupported_samples': int((~supported).sum()), 'contiguous_blocks': len(spans)}
        for number, (i, j) in enumerate(spans):
            record = {'period': period, 'block': number, 'start_utc_s': int(times[i]),
                      'end_utc_s': int(times[j-1]), 'input_samples': int(j-i)}
            result['blocks'].append(record)
            if (j-i-1) * 900 < 72 * 3600:
                record['status'] = 'excluded: less than preregistered72h support'
                continue
            fq, bq = fsb[i:j], bear[i:j]
            maximum_delay = wave_to_end(bear_length, shapes['bear'], bq) + wave_to_end(length, shapes['gridley_historical'], fq)
            record['conservative_wave_delay_s'] = maximum_delay
            if maximum_delay > 48 * 3600:
                record['status'] = 'ineligible: fixed48h spinup does not cover routing memory'
                continue
            bear_field = model.build(bear_length, [model.GaugeRecord(0, shapes['bear'], bq)], int(times[i]), 900)
            mouth = np.asarray(bear_field.flow)[:, -1]
            inflows, _ = tributary_inflows(region, 'feather', last, geo['model_length_m'], len(fq),
                                           {'bear': (mouth, None)}, lambda src, dst: centreline_join(region_dir, src, dst),
                                           last_field_mid_m=last + model.elements_for(length)[-1].mid)
            inflows = [(at - last, values) for at, values in inflows]
            records = [model.GaugeRecord(0, shapes['gridley_historical'], fq)]
            before = model.build(length, records, int(times[i]), 900)
            after = model.build(length, records, int(times[i]), 900, inflows=inflows)
            q0, q1 = np.asarray(before.flow), np.asarray(after.flow)
            a1, u1 = np.asarray(after.area), np.asarray(after.velocity)
            u0 = np.asarray(before.velocity)
            start = 48 * 4
            scored = slice(start, None)
            extra = q1[scored, -1] - q0[scored, -1]
            upstream = np.array([el.mid < join for el in after.elements])
            filename = f'{period}-{number}.npz'
            np.savez_compressed(output / filename, times=times[i:j], fsb=fq, bear=bq, bear_mouth=mouth,
                                before_q=q0, after_q=q1, after_area=a1, before_u=u0, after_u=u1,
                                element_mids=np.array([el.mid for el in after.elements]))
            record.update(status='scored', witness=filename, witness_sha256=digest(output / filename),
                          scored_start_utc_s=int(times[i+start]), scored_samples=len(extra),
                          added_mean_m3s=float(extra.mean()), added_volume_m3=float(np.trapezoid(extra, dx=900)),
                          before_mean_m3s=float(q0[scored, -1].mean()), after_mean_m3s=float(q1[scored, -1].mean()),
                          before_mean_velocity_ms=float(u0[scored, -1].mean()), after_mean_velocity_ms=float(u1[scored, -1].mean()),
                          max_upstream_difference_m3s=float(np.max(np.abs(q1[:, upstream] - q0[:, upstream]))),
                          max_q_minus_au_m3s=float(np.max(np.abs(q1 - a1*u1))))
    result['process_resources'] = {'cpu_s': time.process_time()-cpu, 'wall_s': time.monotonic()-started,
                                    'max_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (output / 'results.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(json.dumps(result, allow_nan=False))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
