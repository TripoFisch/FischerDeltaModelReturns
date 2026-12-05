"""Collect small, public storage evidence; native wheels stay on compute."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile

root = Path(sys.argv[1]).resolve()
out = root / 'public-evidence-v2'
out.mkdir(exist_ok=False)
files = {}
for phase in ('baseline', 'baseline2', 'fixed'):
    for path in sorted(root.glob(phase + '-*.log')):
        files[path.name] = path
    files[phase + '-results.json'] = root / (phase + '-results.json')
for phase in ('baseline2', 'fixed'):
    for name in ('parcel.rs', 'tidal_storage.rs'):
        files[phase + '-' + name + '.txt'] = root / phase / 'crates/fdmr-math/src' / name
    files[phase + '-binding-test.py.txt'] = root / phase / 'python/tests/test_parcel_binding.py'
    bench = root / 'river-benchmarks-v2' / phase
    for name in ('build.log', 'install.log', 'import.log', 'native-behavior.log', 'rhine_dye.log', 'maryland_dye.log',
                 'rhine_dye-results.json', 'maryland_dye-results.json',
                 'rhine_dye-execution.json', 'maryland_dye-execution.json'):
        files[phase + '-' + name] = bench / name
files['river-execution.json'] = root / 'river-benchmarks-v2/execution.json'
for name, path in files.items():
    shutil.copy2(path, out / name)
units = ('fdmr-storage-baseline-j.service', 'fdmr-storage-baseline2-j.service',
         'fdmr-storage-fixed-j.service', 'fdmr-storage-river-benchmarks-j.service',
         'fdmr-storage-river-benchmarks-v2-j.service')
receipts = {}
for unit in units:
    properties = subprocess.check_output(['systemctl', 'show', unit, '-p', 'ActiveState',
        '-p', 'SubState', '-p', 'Result', '-p', 'CPUUsageNSec', '-p', 'MemoryPeak',
        '-p', 'CPUQuotaPerSecUSec', '-p', 'MemoryMax', '-p', 'MemorySwapMax'], text=True)
    receipts[unit] = dict(line.split('=', 1) for line in properties.splitlines())
(out / 'resources.json').write_text(json.dumps(receipts, indent=2) + '\n')
manifest = {p.name: {'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
            for p in sorted(out.iterdir()) if p.is_file()}
(out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
with tarfile.open(root / 'storage-public-evidence-v2.tar.gz', 'w:gz') as bundle:
    for p in sorted(out.iterdir()):
        bundle.add(p, arcname=p.name, recursive=False)
print(json.dumps({'files': len(manifest), 'bytes': sum(x['bytes'] for x in manifest.values()),
                  'archive': str(root / 'storage-public-evidence-v2.tar.gz')}))
