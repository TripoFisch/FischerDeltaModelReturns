"""Read-only source closure shared by selection and independent scoring."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'python'))


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    out = importlib.util.module_from_spec(spec)
    sys.modules[name] = out
    spec.loader.exec_module(out)
    return out


causal = module('independent_causal_runner', HERE.parent / 'river_causal/run.py')
sha, epoch = causal.base.sha, causal.bypass.epoch


def sources(folder, plan_path=HERE / 'selection_plan.json'):
    folder, plan_path = Path(folder), Path(plan_path)
    plan = json.loads(plan_path.read_text())
    index = json.loads((folder / 'index.json').read_text())
    declaration = json.loads((folder / 'declaration.json').read_text())
    if index['plan_sha256'] != sha(plan_path) or declaration['plan_sha256'] != sha(plan_path):
        raise ValueError('Selection plan differs from downloaded source declaration')
    if index['raw_manifest_sha256'] != sha(folder / 'raw_manifest.json'):
        raise ValueError('Source manifest changed')
    manifest = {r['url']: r for r in json.loads((folder / 'raw_manifest.json').read_text())}
    rows = {}
    for item in index['records']:
        receipt = manifest[item['url']]
        path = folder / receipt['path']
        if sha(path) != receipt['sha256']:
            raise ValueError('Retained raw source changed')
        data = json.loads(path.read_bytes())
        values = data if item['source'] == 'cdec' else [f['properties'] for f in data.get('features', [])]
        rows.setdefault((item['source'], item['site']), []).extend(values)
    out, quality = {}, {}
    names = [('usgs', s, {'11446500': 'american', '11424000': 'bear'}.get(s, s)) for s in plan['usgs_sites']]
    names += [('cdec', 'FSB', 'feather_below_yuba')]
    for source, site, name in names:
        out[name], quality[name] = causal.bypass.source_series(rows.get((source, site), []), source, site,
            epoch(plan['download_start_utc']), epoch(plan['download_end_utc']))
    return out, quality, {'plan_sha256': sha(plan_path), 'index_sha256': sha(folder / 'index.json'),
        'manifest_sha256': sha(folder / 'raw_manifest.json'),
        'raw_sha256': {r['path']: r['sha256'] for r in manifest.values()}}
