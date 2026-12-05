"""Reproduce all radar panels and raw-trajectory accounting from public assets.

Uses frozen experiment metric functions, not the hydrodynamic engine. This is
reproduction, not an independent implementation of those metric definitions.
"""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import tarfile
import numpy as np


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


def compare(actual,expected,trail='root'):
    if isinstance(expected,dict):
        if actual.keys()!=expected.keys():raise ValueError('Different keys: '+trail)
        return sum(compare(actual[k],expected[k],trail+'/'+k) for k in expected)
    if isinstance(expected,list):
        if len(actual)!=len(expected):raise ValueError('Different list support: '+trail)
        return sum(compare(a,b,trail+'/'+str(i)) for i,(a,b) in enumerate(zip(actual,expected,strict=True)))
    if isinstance(expected,(int,float)) and not isinstance(expected,bool):
        if not np.isclose(actual,expected,rtol=1e-12,atol=1e-12):raise ValueError('Numeric mismatch: '+trail)
    elif actual!=expected:raise ValueError('Value mismatch: '+trail)
    return 1


def main():
    p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);p.add_argument('--work',type=Path,required=True);a=p.parse_args()
    manifest=json.loads((a.evidence/'manifest.json').read_text());a.work.mkdir(parents=True,exist_ok=False)
    checks=0
    for asset in manifest['assets']:
        path=a.evidence/asset['file']
        if sha(path)!=asset['sha256']:raise ValueError('Public asset hash differs: '+str(path))
        if path.name.endswith('.tar.gz'):
            with tarfile.open(path) as archive:archive.extractall(a.work,filter='data')
        for member in asset.get('members',[]):
            if sha(a.work/member['path'])!=member['sha256']:raise ValueError('Public member hash differs')
    lane=a.work/'tools/validation/coastal_flux_e3_eval';radar=module(lane/'score_radar.py','public_e3_radar')
    replay=module(lane/'score_replays.py','public_e3_replay');convergence=module(lane/'score_convergence.py','public_e3_convergence')
    plan=json.loads((a.work/'tools/validation/coastal_currents/plan.json').read_text())
    radar_results=json.loads((a.work/'radar/results.json').read_text());radar_rows=0
    for cohort in manifest['radar']:
        for asset in cohort['assets']:
            if sha(a.evidence/asset['file'])!=asset['sha256']:raise ValueError('Sparse vector/support identity changed')
        support=next(x for x in cohort['assets'] if x['role'].startswith('complete support'))
        with np.load(a.evidence/support['file']) as held:meta=dict(held)
        shape=tuple(meta.pop('mask_shape'));indices=meta.pop('scored_flat_indices');mask=np.zeros(shape,bool);mask.ravel()[indices]=True
        data={**meta,'mask':mask};seen=[]
        for asset in cohort['assets']:
            if 'rows' not in asset:continue
            with np.load(a.evidence/asset['file']) as held:
                rows=held['row_flat_index'];seen.extend(rows.tolist())
                for key in cohort['vector_keys']:
                    if key not in data:data[key]=np.full(shape,np.nan,dtype=held[key].dtype)
                    data[key].ravel()[rows]=held[key]
        if not np.array_equal(seen,indices):raise ValueError('Sparse rows omit, repeat or change score support')
        actual=radar.panel(data,plan);stem=Path(cohort['source_file']).stem;radar_rows+=len(seen)
        expected=radar_results['instantaneous'] if stem=='instantaneous-pairs' else radar_results['time_operator_sensitivity'][stem.removesuffix('-common-time-pairs')]
        checks+=compare(actual,expected,stem)
    ledgers=0;paired_lookup={};convergence_lookup={}
    for group,folder in [('paired','eval-i2-specs'),('convergence','eval-i2-convergence-specs')]:
        specs=json.loads((a.work/folder/'receipt.json').read_text())
        for case in specs['cases']:
            spec=json.loads((a.work/folder/(case['name']+'.json')).read_text())
            rows=[json.loads(s) for s in (a.work/group/(case['name']+'.jsonl')).read_text().splitlines()]
            replay.audit(rows,case['duration_h'],spec['start']);ledgers+=len(rows);values=[replay.metrics(r) for r in rows]
            if group=='paired':paired_lookup[case['name']]=values
            else:convergence_lookup[(case['site'],case['branch'],case['integration_step_s'])]=values
    dye=json.loads((a.work/'eval-i2-dye-scores/results.json').read_text())
    for case in dye['cases']:
        values=paired_lookup[case['name']]
        for age,expected in case['panels'].items():checks+=compare(values[int(age)-1],expected,case['name']+'/'+age)
    by_key={(c['site'],c['phase_hour'],c['mode'],c['seed'],c['branch']):c for c in dye['cases']}
    for pair in dye['paired']:
        key=tuple(pair[k] for k in ['site','phase_hour','mode','seed'])
        old=by_key[(*key,'control')];new=by_key[(*key,'E3')]
        actual={age:{k:new['panels'][age][k]-old['panels'][age][k] for k in old['panels'][age]} for age in old['panels']}
        checks+=compare(actual,pair['difference'],'paired/'+str(key))
    for site,modes in dye['summary'].items():
        for mode,groups in modes.items():
            for branch,panels in groups.items():
                selected=[c for c in (dye['paired'] if branch=='paired' else dye['cases'])
                          if c['site']==site and c['mode']==mode and (branch=='paired' or c['branch']==branch)]
                for age,expected in panels.items():
                    data=[c['difference' if branch=='paired' else 'panels'][str(int(c['duration_h'])) if age=='tail' else age] for c in selected]
                    actual={k:replay.stats([row[k] for row in data]) for k in data[0]}
                    checks+=compare(actual,expected,'summary/'+site+'/'+mode+'/'+branch+'/'+age)
    refined=json.loads((a.work/'eval-i2-convergence-scores/results.json').read_text())
    for group in refined['comparisons']:
        for key,expected in group['metrics'].items():
            values={step:np.array([r[key] for r in convergence_lookup[(group['site'],group['branch'],step)]]) for step in [60,30,15]}
            coarse=convergence.difference(values[60],values[30]);fine=convergence.difference(values[30],values[15])
            actual={'60_minus30':coarse,'30_minus15':fine,'engineering_fraction_gate':convergence.passes(coarse['time_mean_absolute'],fine['time_mean_absolute']) if key in convergence.FRACTIONS else None}
            checks+=compare(actual,expected,group['site']+'/'+group['branch']+'/'+key)
    result={'pass':True,'scope':'Public-only frozen-metric reproduction, not independent hydrodynamic replay or independent metric implementation.',
            'comparison_checks':checks,'radar_scored_rows':radar_rows,'raw_hourly_mass_ledgers':ledgers,
            'manifest_sha256':sha(a.evidence/'manifest.json'),'source_sha256':sha(__file__),
            'promotion_forbidden':manifest['promotion_forbidden'],'native_candidate_eligible':False}
    (a.work/'reproduction-receipt.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))


if __name__=='__main__':main()
