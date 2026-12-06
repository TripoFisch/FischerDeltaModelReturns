"""Bounded acquisition for the frozen Gate current follow-up protocol."""
import hashlib
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path

PLAN_SHA = '384626dd460bf39b6c4cb4916b5e97beaedf90e7a1cddfabd5c2ba429a304a90'
ARCHIVE_SHA = 'e4d95ed5292a4c54d694ddc1745f1ea380ee2c906af94179846c2bca53f8d50d'
SNAPSHOT_SHA = '2fd65cea15768d1388546a2d751b910df108c56c69db3f2bd0c0dc98362c6ce5'
OLD = Path('/srv/fdmr-compute/research/gate-adcp-20261206t')
FIRST = datetime(2017, 2, 27, 17, tzinfo=UTC)


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        while block := stream.read(1024 * 1024):
            h.update(block)
    return h.hexdigest()


def descriptor(valid):
    cycle = valid.replace(minute=0, second=0, microsecond=0)
    while cycle.hour not in (3, 9, 15, 21):
        cycle += timedelta(hours=1)
    n = 6 - int((cycle - valid).total_seconds() / 3600)
    name = f'nos.sfbofs.fields.n{n:03d}.{cycle:%Y%m%d}.t{cycle:%H}z.nc'
    return {'valid_time_utc': valid.isoformat(), 'file': name,
            'url': f'https://www.ncei.noaa.gov/thredds/fileServer/model-sfbofs-files/{cycle:%Y/%m}/{name}'}


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def run(root):
    for name in ('originals', 'evidence', 'source'):
        (root / name).mkdir(parents=True, exist_ok=True)
    assert sha(root / 'source' / 'plan.json') == PLAN_SHA
    archive = root / 'originals' / '2017_February.zip'
    if not archive.exists():
        os.link(OLD / 'originals' / archive.name, archive)
    assert sha(archive) == ARCHIVE_SHA
    receipts = []
    for i in range(20):
        row = descriptor(FIRST + timedelta(hours=i))
        path = root / 'originals' / row['file']
        row['attempts'] = []
        retained = OLD / 'originals' / path.name
        if retained.exists():
            assert sha(retained) == SNAPSHOT_SHA
            if not path.exists():
                os.link(retained, path)
            row['retained_from_previous_audit'] = str(retained)
        elif path.exists():
            raise ValueError('Fresh acquisition root contains unreceipted model file')
        else:
            for attempt in range(2):
                record = {'attempt': attempt + 1, 'started_utc': datetime.now(UTC).isoformat()}
                row['attempts'].append(record)
                part = path.with_suffix(f'.attempt{attempt + 1}.part')
                try:
                    req = urllib.request.Request(row['url'], headers={'User-Agent': 'FDMR bounded historical diagnostic'})
                    with urllib.request.urlopen(req, timeout=45) as response, part.open('wb') as output:
                        record.update(status=response.status, headers=dict(response.headers))
                        n = 0
                        while block := response.read(1024 * 1024):
                            n += len(block)
                            if n > 60_000_000:
                                raise ValueError('Source exceeds frozen 60 MB limit')
                            output.write(block)
                    part.replace(path)
                    record['completed_utc'] = datetime.now(UTC).isoformat()
                    break
                except (OSError, urllib.error.URLError, ValueError) as exc:
                    record.update(error=repr(exc), partial_bytes=part.stat().st_size if part.exists() else 0)
                    transient = isinstance(exc, (TimeoutError, ConnectionError, urllib.error.URLError))
                    if isinstance(exc, urllib.error.HTTPError):
                        transient = exc.code in (408, 429, 500, 502, 503, 504)
                    if not transient:
                        break
        if path.exists():
            row.update(available=True, bytes=path.stat().st_size, sha256=sha(path))
        else:
            row['available'] = False
        receipts.append(row)
        save(root / 'evidence' / 'source-receipts.json', {'plan_sha256': PLAN_SHA, 'archive_sha256': ARCHIVE_SHA, 'fields': receipts})
        print(json.dumps({k: row[k] for k in ('valid_time_utc', 'file', 'available')}), flush=True)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
