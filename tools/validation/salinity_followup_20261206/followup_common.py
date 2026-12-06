"""Bounded helpers for an immutable observation-arrival audit."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

NAMES = ('free', 'once_initialized', 'native_cadence', 'persistence', 'previous_24h_repeat', 'preceding_25h_mean')
VERSIONS = ('original_store_capture', 'supplemental_preorigin_primary_s6')
PREFIX = 'tools/validation/salinity_followup_20261206'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_bytes())


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.write('\n')


def sources(root):
    root = Path(root)
    for name, record in read(root / 'source-provenance.json').items():
        if sha(root / name) != record['sha256']:
            raise ValueError('retained source changed: ' + name)
    sys.path.insert(0, str(root / 'sources'))
    result = {}
    for name in ('compare', 'full_audit_v2', 'audit_v2', 'methods'):
        spec = importlib.util.spec_from_file_location(name, root / 'sources' / (name + '.py'))
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        result[name] = module
    return result


def verify_freeze(root):
    root = Path(root).resolve()
    frozen = read(root / 'freeze.json')
    for name, digest in frozen['members'].items():
        path = root / name
        if not path.resolve().is_relative_to(root) or path.is_symlink() or sha(path) != digest:
            raise ValueError('frozen member changed: ' + name)
    workspace = root.parents[2]
    for record in read(root / 'prerequisites.json')['selected_members'].values():
        path = workspace / record['destination']
        if not path.resolve().is_relative_to(workspace) or path.is_symlink():
            raise ValueError('unsafe prerequisite path')
        if path.stat().st_size != record['bytes'] or sha(path) != record['sha256']:
            raise ValueError('prior frozen prerequisite changed: ' + record['destination'])
    return frozen
