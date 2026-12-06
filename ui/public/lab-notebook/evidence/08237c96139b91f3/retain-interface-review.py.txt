"""Retain the exact earlier UI sources and a read-only native routing review.
python retain-interface-review.py REPO UI_EVIDENCE
This inspects source only; it does not execute a parcel simulation.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

repo, out = map(Path, sys.argv[1:])
sha = lambda b: hashlib.sha256(b).hexdigest()
original = json.loads((out / 'placement-receipt.json').read_bytes())
snapshots = []
for name in ('displayWater.ts', 'displayWater.test.ts', 'App.svelte', 'reach.ts'):
    rel = 'ui/src/ui/' + name
    raw = (repo / rel).read_bytes()
    if name == 'App.svelte':
        lines = []
        skip = False
        for line in raw.splitlines(keepends=True):
            stripped = line.strip()
            if skip:
                if stripped == b'{/if}':
                    skip = False
                continue
            if (stripped.startswith(b'import { interfaceGaps,')
                    or stripped.startswith(b'let missingInterfaces =')
                    or stripped == b'missingInterfaces = interfaceGaps(index);'):
                continue
            if stripped.startswith(b'{#if missingInterfaces.length}'):
                skip = b'{/if}' not in stripped
                continue
            lines.append(line)
        raw = b''.join(lines)
    expected = original['inputs'][rel]
    assert sha(raw) == expected, (rel, sha(raw), expected)
    target = out / (name + '.before-interface.txt')
    if target.exists():
        assert target.read_bytes() == raw
    else:
        target.write_bytes(raw)
    snapshots.append({'file': target.name, 'source': rel, 'sha256': expected})

def excerpt(file, marker, count):
    raw = (repo / file).read_bytes()
    lines = raw.decode().splitlines()
    first = next(i for i, line in enumerate(lines) if marker in line)
    return {'file': file, 'sha256': sha(raw), 'line': first + 1,
            'excerpt': '\n'.join(lines[first:first + count])}

paths = [
    excerpt('ui/src/compute/worker.ts', 'function joinNetwork(', 6),
    excerpt('ui/src/compute/worker.ts', 'const cuts = h.cuts ?? [];', 13),
    excerpt('crates/fdmr-compute/src/network/joins.rs', 'pub fn set_cuts(', 12),
    excerpt('crates/fdmr-compute/src/network/routing.rs', 'if self.is_sea[n] {', 9),
    excerpt('crates/fdmr-compute/src/network/mod.rs', 'Fate::ToSea => self.balance.to_sea += mass,', 12),
    excerpt('crates/fdmr-compute/src/region.rs', 'b.to_sea += r.to_sea;', 7),
    excerpt('ui/src/compute/worker.ts', 'toSea: b.to_sea,', 7),
]
files = ['ui/src/ui/App.svelte', 'ui/src/ui/interfaceSupport.ts', 'ui/src/ui/interfaceSupport.test.ts',
         'ui/src/compute-interface/format.ts', 'text/en.json']
receipt = {'schema': 1, 'reviewed_utc': datetime.now(timezone.utc).isoformat(),
           'classification': 'Read-only source review and UI regression; no native execution, browser verification, or parcel dynamics change',
           'finding': 'With owned/cuts/junctions empty, no network-to-mesh crossing is registered. Residual outward flow at a sea boundary routes Fate::ToSea and is counted in to_sea, not lost_at_join or the receiving mesh inventory.',
           'scope': 'This establishes the existing routing path. It does not claim how much dye reaches each outlet in a particular run, or validate current/forecast skill.',
           'consumer': 'Declared support/unsupported metadata controls compact status and named missing connections only. Legacy empty joins do not imply a new warning. The mass label is Out of the network.',
           'tests': {'node': '9 passed: 2 interface metadata, 1 cache URL, 6 drawing/placement', 'svelte_check': '0 errors, 0 warnings'},
           'exact_initial_placement_source_snapshots': snapshots, 'native_path': paths,
           'current_source_sha256': {p: sha((repo/p).read_bytes()) for p in files}}
with (out / 'interface-support-review.json').open('x', encoding='utf-8') as stream:
    json.dump(receipt, stream, indent=2)
    stream.write('\n')
print(json.dumps({'status':'pass', 'exact_previous_sources':len(snapshots), 'source_path_excerpts':len(paths)}))
