"""Check patch compatibility from this checkout and its companion website."""
from pathlib import Path
import hashlib
import json
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[3]
RELEASE = '2.1.3'


def read(path):
    return json.loads(path.read_bytes())


def check(site):
    for file in ['Cargo.toml', 'python/pyproject.toml', 'crates/fdmr-py/pyproject.toml']:
        meta = tomllib.loads((ROOT / file).read_text(encoding='utf8'))
        pkg = meta['workspace']['package'] if 'workspace' in meta else meta['project']
        assert pkg['version'] == RELEASE
    for file in ['ui/package.json', 'ui/package-lock.json']:
        assert read(ROOT / file)['version'] == RELEASE
    locks = tomllib.loads((ROOT / 'Cargo.lock').read_text(encoding='utf8'))
    packages = [p for p in locks['package'] if p['name'].startswith('fdmr-')]
    assert len(packages) == 5 and all(p['version'] == RELEASE for p in packages)
    reports = site / 'site/dist/sturgeon/scorecards'
    original = reports / '2.1.2.json'
    previous = read(original)
    assert previous['release'] == '2.1.2'
    current = read(reports / (RELEASE + '.json'))
    assert current == {**previous, 'release': RELEASE}
    ids = {r['id'] for r in current['regions']}
    assert len(ids) == len(current['regions']) == 9
    assert all((ROOT / 'regions' / region / 'region.toml').is_file() for region in ids)
    print('versions and all nine regions match')
    print('prior card', hashlib.sha256(original.read_bytes()).hexdigest())
    print('new card', hashlib.sha256((reports / (RELEASE + '.json')).read_bytes()).hexdigest())


if __name__ == '__main__':
    check(Path(sys.argv[1]).resolve())
