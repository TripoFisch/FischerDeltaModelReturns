"""Independently check original spec identity, copied manifests and current bytes."""
import argparse
import hashlib
import json
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('root', type=Path)
p.add_argument('prior', type=Path)
p.add_argument('output', type=Path)
a = p.parse_args()


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


prior_path = a.prior / 'eval-i2-specs/receipt.json'
prior = {c['name']: c for c in read(prior_path)['cases']}
reference = None
proof = {}
cases = []
cohorts = []
for path in sorted(a.root.glob('*-specs*/receipt.json')):
    receipt = read(path)
    if 'fields' not in receipt or 'cohort' not in receipt:
        continue
    assert receipt['prior_receipt_sha256'] == sha(prior_path)
    if reference is None:
        reference = receipt['fields']
    assert reference == receipt['fields'], path
    for case in receipt['cases']:
        previous = prior[case['prior_name']]
        assert sha(Path(previous['file'])) == previous['sha256'] == case['prior_spec_sha256']
        assert sha(Path(case['file'])) == case['sha256']
        old_spec = read(Path(previous['file']))
        new_spec = read(Path(case['file']))
        assert old_spec['meshes'] == new_spec['meshes'], case['name']
        runtime = {}
        for mesh in old_spec['meshes']:
            for field in mesh['days']:
                key = mesh['id'], Path(field).name
                assert key not in runtime
                runtime[key] = field
        declared = {}
        for field in previous['field_identity']:
            key = field['mesh'], Path(field['path']).name
            assert key not in declared
            declared[key] = field
        assert runtime.keys() == declared.keys()
        for key in runtime:
            field = declared[key]
            actual_path = runtime[key]
            assert reference[actual_path] == field['sha256']
            binding = (field['path'], actual_path)
            if binding not in proof:
                old_hash, new_hash = sha(Path(field['path'])), sha(Path(actual_path))
                assert old_hash == new_hash == field['sha256']
                proof[binding] = {'mesh': key[0], 'day': key[1], 'manifest_path': field['path'],
                    'runtime_path': actual_path, 'manifest_actual_sha256': old_hash,
                    'runtime_actual_sha256': new_hash,
                    'manifest_resolves_to_runtime': Path(field['path']).resolve() == Path(actual_path).resolve()}
        cases.append(case['name'])
    cohorts.append({'path': str(path), 'sha256': sha(path), 'cases': len(receipt['cases'])})
for path, expected in reference.items():
    assert sha(Path(path)) == expected, path
result = {'passed': True, 'classification': 'metadata path alias mismatch; no byte mutation detected',
    'source_sha256': sha(Path(__file__)), 'prior_receipt_sha256': sha(prior_path),
    'cohorts': cohorts, 'case_bindings_checked': len(cases),
    'current_field_files_hashed': len(reference), 'unique_mesh_day_bindings': len(proof),
    'bindings': list(proof.values()),
    'literal_manifest_paths_absent_from_current_map': sum(x['manifest_path'] not in reference for x in proof.values()),
    'all_manifest_paths_resolve_to_runtime': all(x['manifest_resolves_to_runtime'] for x in proof.values())}
a.output.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({k: v for k, v in result.items() if k not in ('bindings', 'cohorts')}))
