"""Streaming WinRiver-II Classic ASCII decoder for USGS DOI 10.5066/F7639P1N.

One ensemble is held in memory. No filling, interpolation or time-zone guessing.
The original numerical rows accompany all normalized values. See source README.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import zipfile
from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path


class FormatError(ValueError):
    pass


def clean(value, sentinel=None, factor=1.0):
    return None if not math.isfinite(value) or value == sentinel else value * factor


def clock(fields):
    """The release is 2016/17; reject ambiguous two-digit years outside it."""
    y, mo, d, h, mi, s, hundredths = fields
    if y in (16, 17):
        y += 2000
    if y not in (2016, 2017) or not 0 <= hundredths <= 99:
        raise ValueError('clock outside declared release or invalid hundredths')
    return datetime(y, mo, d, h, mi, s, hundredths * 10000)


def utc_clock(local, evidence):
    """Require an explicit verified fixed-offset clock record, never a DST guess."""
    if not evidence or evidence.get('status') != 'verified' or evidence.get('offset_seconds') != -28800:
        return None
    return local.replace(tzinfo=timezone(timedelta(hours=-8))).astimezone(UTC).isoformat()


class Reader:
    def __init__(self, binary, name):
        self.binary, self.name, self.line, self.bytes = binary, name, 0, 0
        self.blank_ensemble_boundary_lines = 0
        self.hash = hashlib.sha256()

    def read(self, eof=False):
        raw = self.binary.readline()
        if not raw:
            if eof:
                return None
            self.fail('unexpected EOF within ensemble')
        self.line += 1
        self.bytes += len(raw)
        self.hash.update(raw)
        return raw.decode('ascii').rstrip('\r\n')

    def fail(self, message):
        raise FormatError(f'{self.name}:{self.line}: {message}')

    def numbers(self, text, length):
        try:
            values = tuple(float(t) for t in text.split())
        except ValueError as error:
            self.fail(str(error))
        if len(values) != length:
            self.fail(f'expected {length} fields, got {len(values)}; omitted fields cannot be aligned safely')
        return values


def ensembles(reader, time_evidence=None):
    notes = [reader.read(), reader.read()]
    config = reader.numbers(reader.read(), 7)
    if config[0] <= 0 or config[3] != int(config[3]):
        reader.fail('invalid cell configuration')
    section, boundary_blanks, pending_section = 1, 0, True
    while (text := reader.read(eof=True)) is not None:
        if not text.strip():
            reader.blank_ensemble_boundary_lines += 1
            boundary_blanks += 1
            continue
        # Three March exports concatenate a new classic-ASCII file section.
        # Require its two blank note lines plus exact seven-field configuration;
        # retain section identity so restarted clocks/ensemble IDs are visible.
        if boundary_blanks == 2 and len(text.split()) == 7:
            config = reader.numbers(text, 7)
            if config[0] <= 0 or config[3] != int(config[3]):
                reader.fail('invalid repeated configuration')
            section += 1
            notes = ['', '']
            boundary_blanks = 0
            pending_section = True
            continue
        boundary_blanks = 0
        start_line = reader.line
        r1 = reader.numbers(text, 13)
        if any(v != int(v) for v in r1[:9]):
            reader.fail('noninteger clock, sequence or averaging count')
        if r1[8] < 1:
            reader.fail('averaging count must be positive')
        try:
            local = clock(tuple(int(x) for x in r1[:7]))
        except ValueError as error:
            reader.fail(str(error))
        r2 = reader.numbers(reader.read(), 12)
        r3 = reader.numbers(reader.read(), 5)
        # README navigation field 1 is an empty label; actual payload has five fields.
        r4 = reader.numbers(reader.read(), 5)
        r5 = reader.numbers(reader.read(), 9)
        r6 = reader.read().split()
        if len(r6) != 6 or r6[1] not in ('cm', 'ft') or r6[2] not in ('BT', 'GGA', 'VTG', 'NONE') or r6[3] not in ('dB', 'counts'):
            reader.fail('unsupported scaling/reference row')
        try:
            n = int(r6[0])
            intensity_scale, absorption = map(float, r6[4:])
        except ValueError as error:
            reader.fail(str(error))
        if not 0 <= n <= 10000:
            reader.fail('unsafe bin count')
        velocity_factor = .01 if r6[1] == 'cm' else .3048
        length_factor = 1. if r6[1] == 'cm' else .3048
        discharge_factor = length_factor ** 3
        raw_bins, bins = [], []
        for _ in range(n):
            raw = reader.numbers(reader.read(), 13)
            raw_bins.append(raw)
            depth = clean(raw[0], factor=length_factor)
            # Configuration cell length is explicitly cm, independently of row-6 unit.
            half = config[0] * .005
            bins.append({
                'depth_m': depth,
                'cell_interval_m': [depth - half, depth + half] if depth is not None else None,
                'speed_m_s': clean(raw[1], -32768, velocity_factor),
                'direction_degrees': clean(raw[2], -32768),
                'east_m_s': clean(raw[3], -32768, velocity_factor),
                'north_m_s': clean(raw[4], -32768, velocity_factor),
                'up_m_s': clean(raw[5], -32768, velocity_factor),
                'error_m_s': clean(raw[6], -32768, velocity_factor),
                'backscatter': [clean(v, 255) for v in raw[7:11]],
                'percent_good': clean(raw[11]),
                'discharge_m3_s': clean(raw[12], 2147483647, discharge_factor),
            })
        lat, lon = (clean(v, 30000) for v in r4[:2])
        nav_valid = lat is not None and lon is not None and -90 <= lat <= 90 and -180 <= lon <= 180
        d = {name: clean(r5[i], 2147483647, discharge_factor) for name, i in
             [('measured_middle', 0), ('estimated_top', 1), ('estimated_bottom', 2),
              ('estimated_start_shore', 3), ('estimated_end_shore', 5)]}
        pending_section = False
        yield {
            'line': start_line, 'section': section, 'notes': notes, 'configuration_raw': config,
            'clock_raw': r1[:7], 'clock_local': local.isoformat(), 'clock_utc': utc_clock(local, time_evidence),
            'number': int(r1[7]), 'ensembles_averaged': int(r1[8]),
            'averaging_interval_seconds': None, 'averaging_interval_status': 'not explicitly exported',
            'pitch_degrees': r1[9], 'roll_degrees': r1[10], 'corrected_heading_degrees': r1[11], 'temperature_C': r1[12],
            'units_raw': r6[1], 'velocity_reference': r6[2], 'intensity_units': r6[3],
            'intensity_scale': intensity_scale, 'sound_absorption_db_m': absorption,
            'reference_velocity_m_s': [clean(v, -32768, velocity_factor) for v in r2[:4]],
            'depth_sounder_m': clean(r2[4], factor=length_factor),
            'gga_altitude_m': clean(r2[5], factor=length_factor), 'gga_altitude_range_m': clean(r2[6], factor=length_factor),
            'gga_hdop_satellites_raw': r2[7], 'beam_depths_m': [clean(v, factor=length_factor) for v in r2[8:]],
            'elapsed_distance_m': clean(r3[0], factor=length_factor), 'elapsed_seconds': clean(r3[1]),
            'distance_north_m': clean(r3[2], factor=length_factor), 'distance_east_m': clean(r3[3], factor=length_factor),
            'distance_made_good_m': clean(r3[4], factor=length_factor),
            'latitude': lat, 'longitude': lon, 'navigation_valid': nav_valid,
            'navigation_velocity_m_s': [clean(v, -32768, length_factor) for v in r4[2:4]],
            'navigation_distance_m': clean(r4[4], factor=length_factor),
            'discharge_m3_s': d,
            'start_shore_distance_m': clean(r5[4], factor=length_factor), 'end_shore_distance_m': clean(r5[6], factor=length_factor),
            'measured_middle_bounds_m': [clean(v, factor=length_factor) for v in r5[7:]],
            'raw_rows': [r1, r2, r3, r4, r5, r6], 'raw_bins': raw_bins, 'bins': bins,
        }
    if pending_section:
        reader.fail('configuration section has no complete ensemble')


class Stats:
    def __init__(self):
        self.n, self.total, self.squares = 0, 0., 0.
        self.lo, self.hi = math.inf, -math.inf

    def add(self, v):
        if v is not None and math.isfinite(v):
            self.n += 1
            self.total += v
            self.squares += v * v
            self.lo, self.hi = min(self.lo, v), max(self.hi, v)

    def out(self):
        return {'n': self.n, 'sum': self.total, 'mean': self.total / self.n if self.n else None,
                'rms': math.sqrt(self.squares / self.n) if self.n else None,
                'min': self.lo if self.n else None, 'max': self.hi if self.n else None}


def summarize(reader):
    counts, refs, averaging, pg = Counter(), Counter(), Counter(), Counter()
    stats, discharge, profiles = defaultdict(Stats), defaultdict(Stats), defaultdict(lambda: defaultdict(Stats))
    first, last, previous = None, None, None
    first_record = None
    sections = {}
    for e in ensembles(reader):
        if first is None:
            first, first_record = e['clock_local'], {k: v for k, v in e.items() if k not in ('raw_bins', 'bins')}
        last = e['clock_local']
        now = datetime.fromisoformat(last)
        if previous is not None:
            dt = (now - previous).total_seconds()
            stats['neighbor_start_interval_s'].add(dt)
            counts['nonpositive_clock_steps'] += dt <= 0
        previous = now
        counts['ensembles'] += 1
        sections.setdefault(e['section'], {'first_clock': e['clock_local'], 'line': e['line'], 'configuration_raw': e['configuration_raw']})
        sections[e['section']].update(last_clock=e['clock_local'], last_discharge_m3_s=e['discharge_m3_s'])
        refs[e['velocity_reference']] += 1
        averaging[e['ensembles_averaged']] += 1
        counts['navigation_valid_ensembles'] += e['navigation_valid']
        if e['navigation_valid']:
            stats['latitude'].add(e['latitude']); stats['longitude'].add(e['longitude'])
        for v in e['beam_depths_m']:
            stats['beam_depth_m'].add(v)
        stats['elapsed_seconds'].add(e['elapsed_seconds'])
        stats['elapsed_distance_m'].add(e['elapsed_distance_m'])
        for k, v in e['discharge_m3_s'].items():
            discharge[k].add(v)
        lower, upper = e['measured_middle_bounds_m']
        counts['invalid_measured_middle_bounds'] += lower is None or upper is None or lower > upper
        bin_q = 0.
        bin_q_n = 0
        for b, raw in zip(e['bins'], e['raw_bins']):
            counts['bins'] += 1
            for j in (1, 2, 3, 4, 5, 6):
                counts['velocity_sentinel_fields'] += raw[j] == -32768
            counts['backscatter_sentinel_fields'] += sum(v == 255 for v in raw[7:11])
            counts['discharge_sentinel_bins'] += raw[12] == 2147483647
            pg[str(b['percent_good'])] += 1
            z, u, v = b['depth_m'], b['east_m_s'], b['north_m_s']
            valid = u is not None and v is not None
            counts['finite_horizontal_bins'] += valid
            stats['exported_cell_depth_m'].add(z)
            in_middle = lower is not None and upper is not None and z is not None and lower <= z <= upper
            counts['finite_horizontal_in_middle_bins'] += valid and in_middle
            counts['finite_horizontal_with_navigation_in_middle_bins'] += valid and in_middle and e['navigation_valid']
            counts['finite_horizontal_outside_middle_bins'] += valid and not in_middle
            if valid:
                speed = math.hypot(u, v)
                stats['finite_horizontal_speed_m_s'].add(speed)
                if b['speed_m_s'] is not None:
                    stats['speed_component_rounding_difference_m_s'].add(speed - b['speed_m_s'])
            if valid and in_middle and e['navigation_valid']:
                depth_group = next((label for lim, label in [(2,'0-2m'),(10,'2-10m'),(30,'10-30m'),(60,'30-60m')] if z < lim), '60m+')
                p = profiles[depth_group]
                for name in ('east_m_s','north_m_s','up_m_s','error_m_s','percent_good'):
                    p[name].add(b[name])
                p['speed_m_s'].add(math.hypot(u, v))
            if b['discharge_m3_s'] is not None:
                bin_q += b['discharge_m3_s']; bin_q_n += 1
        if bin_q_n and e['discharge_m3_s']['measured_middle'] is not None:
            stats['sum_bins_minus_measured_middle_m3_s'].add(bin_q - e['discharge_m3_s']['measured_middle'])
    return {'counts': dict(counts), 'references': dict(refs), 'averaging_counts': dict(averaging),
            'percent_good_histogram': dict(pg), 'start_raw_clock': first, 'end_raw_clock': last,
            'stats': {k:v.out() for k,v in stats.items()},
            'discharge_export_rows': {k:{kk:vv for kk,vv in v.out().items() if kk != 'sum'} for k,v in discharge.items()},
            'discharge_semantics': 'Leader row values are running cumulative components in these exports, confirmed independently against bin increments. Do not sum leader rows. Last values retained per concatenated section; measured middle and estimated portions remain distinct.',
            'depth_diagnostics': {k:{kk:vv.out() for kk,vv in v.items()} for k,v in profiles.items()},
            'first_ensemble_metadata': first_record,
            'sections': sections,
            'sha256': reader.hash.hexdigest(), 'expanded_bytes': reader.bytes, 'line_count': reader.line,
            'blank_ensemble_boundary_lines': reader.blank_ensemble_boundary_lines}


def file_hash(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        while block := f.read(1024 * 1024):
            h.update(block)
    return h.hexdigest()


def run(source, output):
    output.mkdir(parents=True, exist_ok=True)
    files, archives, failures = [], [], []
    for archive in sorted(source.glob('*.zip')):
        archives.append({'name': archive.name, 'bytes': archive.stat().st_size, 'sha256': file_hash(archive)})
        with zipfile.ZipFile(archive) as z:
            for member in sorted(z.infolist(), key=lambda x:x.filename):
                if member.is_dir():
                    continue
                if not member.filename.upper().endswith('.TXT'):
                    failures.append({'archive': archive.name, 'member': member.filename, 'error': 'unexpected non-ASCII member'})
                    continue
                try:
                    with z.open(member) as f:
                        result = summarize(Reader(f, member.filename))
                    if result['expanded_bytes'] != member.file_size:
                        raise ValueError('expanded byte count mismatch')
                    result.update(archive=archive.name, member=member.filename, zip_crc32=f'{member.CRC:08x}')
                    files.append(result)
                    print(json.dumps({'member': member.filename, 'ensembles': result['counts'].get('ensembles'), 'bins': result['counts'].get('bins')}), flush=True)
                except Exception as error:  # noqa: BLE001 - preserve every per-file failure; continue the full inventory.
                    failures.append({'archive': archive.name, 'member': member.filename, 'error': f'{type(error).__name__}: {error}'})
                (output/'parse-progress.json').write_text(json.dumps({'files_complete':len(files),'failures':failures},indent=2)+'\n')
    result = {'schema': 1, 'archives': archives, 'files': files, 'failures': failures,
              'clock_status': 'raw local clock retained; see separate primary-source reconciliation',
              'model_scored_pairs': 0, 'scope': 'Data diagnostics only; no infilling or model score.'}
    (output/'parsed-summary.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    return result


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    result=run(args.source,args.output)
    if result['failures']:
        raise SystemExit(1)
