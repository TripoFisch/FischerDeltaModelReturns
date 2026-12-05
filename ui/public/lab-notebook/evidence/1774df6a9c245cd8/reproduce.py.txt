"""Offline reproduction of every Bay control panel and geometry/support masks."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from evaluate import module, projection, coverage


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('payload',type=Path)
    p.add_argument('manifest',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    root=a.payload
    manifest=json.loads(a.manifest.read_text())
    for item in manifest['files']:
        path=root/item['file']
        assert path.is_relative_to(root) and path.stat().st_size==item['bytes'] and sha(path)==item['sha256']
    result=json.loads((root/'results.json').read_text())
    preparation=json.loads((root/'preparation.json').read_text())
    assert sha(root/'plan.json')==preparation['plan_sha256']==result['plan_sha256']
    assert all(sha(root/'methods'/k)==v for k,v in preparation['methods'].items())
    controls=module(root/'methods/tools/validation/coastal_current_contest/controls.py')
    model=controls.METRICS._model
    comparison=json.loads((root/'methods/tools/validation/coastal_currents/plan.json').read_text())
    chunks=[]
    for item in result['pair_files']:
        path=root/'pairs'/item['file']
        assert sha(path)==item['sha256']
        with np.load(path) as z: v={k:z[k] for k in z.files}
        if item['file']=='locations.npz': data=v
        else: chunks.append(v)
    data.update({k:np.concatenate([c[k] for c in chunks]) for k in chunks[0]})
    assert np.array_equal(data['t'],np.arange(1795219200,1796428800,3600))
    checks=0
    error=0.
    for name,chosen in [('bay_owned_all',np.ones(len(data['lat']),bool)),('bay_inside_Gate',data['gate_inside']),('bay_outside_Gate',~data['gate_inside'])]:
        actual=controls.panels({**data,'mask':data['mask']&chosen[None,:]},comparison)
        n,e=controls.compare(result['panels'][name],actual)
        checks+=n
        error=max(error,e)
    with np.load(root/'geometry.npz') as z:g={k:z[k] for k in z.files}
    with np.load(root/'ownership.npz') as z:o={k:z[k] for k in z.files}
    px,py,bp=projection(g['full_bay_lon'],g['full_bay_lat'],g['full_bay_x'],g['full_bay_y'],o['lon'],o['lat'])
    found,weight=model.containing_weights(g['bay_serialized_x'],g['bay_serialized_y'],g['bay_serialized_triangles'],px,py)
    cx,cy,cp=projection(g['coast_lon'],g['coast_lat'],g['coast_x'],g['coast_y'],o['lon'],o['lat'])
    coast,_=model.containing_weights(g['coast_serialized_x'],g['coast_serialized_y'],g['coast_serialized_triangles'],cx,cy)
    np.testing.assert_array_equal(found,o['bay_triangle'])
    np.testing.assert_array_equal(coast,o['coast_triangle'])
    np.testing.assert_allclose(weight,o['bay_weight'],rtol=0,atol=1e-12,equal_nan=True)
    ids=np.flatnonzero(found>=0)
    np.testing.assert_array_equal(ids,data['radar_flat_index'])
    np.testing.assert_array_equal(g['bay_inside_gate'][found[ids]],data['gate_inside'])
    np.testing.assert_allclose(weight[ids],data['weight'],rtol=0,atol=1e-12)
    np.testing.assert_array_equal(g['bay_serialized_triangles'][found[ids]],data['triangle'])
    np.testing.assert_array_equal(np.isfinite(data['observation']),o['radar_finite'][:,ids])
    common=np.zeros(o['radar_finite'].shape,bool)
    repeat=np.zeros_like(common)
    common[:,ids]=data['mask']
    repeat[:,ids]=np.isfinite(data['repeat24h'])
    coverage_input={'t':o['t'],'lat':o['lat'],'lon':o['lon'],'finite':o['radar_finite'],'repeat_finite':repeat,'bay':found>=0,'coast':coast>=0}
    assert coverage(coverage_input,comparison,common)==result['coverage']
    output={'pass':True,'manifest_sha256':sha(a.manifest),'payload_files':len(manifest['files']),
            'results_sha256':sha(root/'results.json'),'scalars_reproduced':checks,'maximum_absolute_error':error,
            'bay_coast_containment_reproduced':True,'gate_partition_reproduced':True,'all_coverage_stages_exact':True,
            'external_forcing_read':False,'network_access':False,
            'scope':'Public paired-array/geometry reproduction, not a fresh environmental-field or provider acquisition. Full original forcing and NCSS bytes are hash-bound to their retained studies.'}
    a.output.write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(output))


if __name__=='__main__':
    main()
