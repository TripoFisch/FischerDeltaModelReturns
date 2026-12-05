"""Offline public reproduction. Extract every controls-*.tar.gz into one directory."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name,path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('extracted',type=Path)
    p.add_argument('manifest',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    root=a.extracted
    manifest=json.loads(a.manifest.read_text())
    checked=0
    for item in manifest['files']:
        path=root/item['file']
        assert path.is_relative_to(root)
        assert sha(path)==item['sha256'] and path.stat().st_size==item['bytes']
        checked+=1
    runner=load(root/'run_baseline.py','frozen_dye_baseline')
    summary=load(root/'summarize.py','frozen_dye_summary')
    receipt=json.loads((root/'execution.json').read_text())
    assert receipt['success'] is True and len(receipt['cases'])==8
    assert sha(root/'execution.json')==manifest['execution_sha256']
    assert sha(root/'results.json')==manifest['results_sha256']
    expected_source=json.loads((root/'source-manifest.json').read_text())
    assert runner.tree(root/'source')==expected_source
    original_source=json.loads((root/'audited-source-manifest.json').read_text())
    assert {k for k in expected_source if expected_source[k]!=original_source.get(k)}=={
        'tools/validation/tracer_flush/src/main.rs','tools/validation/tracer_flush/src/support.rs'}
    assert receipt['build']['identity']['source_manifest_sha256']==sha(root/'source-manifest.json')
    assert len(receipt['fields'])==105
    for case in receipt['cases']:
        name=case['name']
        sp=root/'specs'/(name+'.json')
        oldsp=root/'reference'/(name+'.json')
        raw=root/'runs'/(name+'.jsonl')
        oldraw=root/'reference'/(name+'.jsonl')
        tagpath=root/'runs'/(name+'.jsonl.support.json')
        for path,key in [(sp,'spec_sha256'),(oldsp,'original_spec_sha256'),(raw,'output_sha256'),(oldraw,'reference_sha256'),(tagpath,'support_tags_sha256')]:
            assert sha(path)==case[key]
            checked+=1
        spec=json.loads(sp.read_text())
        original=json.loads(oldsp.read_text())
        assert {k:v for k,v in spec.items() if k!='support_initial_inside'}==original
        assert runner.origin(spec)==case['origin']
        data=runner.rows(raw)
        tags=json.loads(tagpath.read_text())
        runner.audit(data,spec,tags)
        assert runner.original_rows(data)==runner.rows(oldraw)
        for row in data:
            support=row['dye_support']
            # With immutable one-kg tags and no decay, inactive known tags
            # must exactly equal the aggregate terminal fate mass.
            terminals=sum(row[k] for k in ['canal_exported','exported','diverted','mesh_to_sea','network_to_sea'])
            assert support['censored_terminal']==terminals
            assert support['inside_supported']+support['outside_supported']==row['in_water']+row['canal_in_water']
            checked+=2
    actual=summary.summarize(root)
    assert actual==json.loads((root/'results.json').read_text())
    result={'pass':True,'manifest_sha256':sha(a.manifest),'payload_files':len(manifest['files']),
            'cases':8,'hourly_ledgers':2688,'checks_counted':checked,
            'all_legacy_rows_exact':True,'core_source_unchanged':True,
            'external_forcing_read':False,'summary_exact':True,
            'auditor_sha256':sha(__file__),
            'scope':'Offline reproduction checks complete retained outputs and source/spec identity; it does not rerun native transport without the 105 frozen forcing files.'}
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))


if __name__=='__main__':
    main()
