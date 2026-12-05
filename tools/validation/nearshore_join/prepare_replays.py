"""Expand the frozen phase/seed/site design using exact prior release specs."""
from __future__ import annotations
import argparse
import copy
import datetime as dt
import hashlib
import json
from pathlib import Path

from reconstruct import END


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--prior-tracer', type=Path, required=True)
    p.add_argument('--branches', type=Path, required=True)
    p.add_argument('--plan', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    plan = json.loads(a.plan.read_text())
    templates = {'chipps': 'specs-f2/chipps-{h:02}-published.json', 'delta': 'specs-f2/delta-{h:02}-published.json',
                 'richmond_deep': 'specs-deep-f5/published-{h:02}.json', 'gate_inside': 'specs-f3/gate_inside-{h:02}.json'}
    receipt = {'prepared_utc': dt.datetime.now(dt.timezone.utc).isoformat(), 'plan_sha256': sha(a.plan),
               'source_sha256': sha(Path(__file__)), 'cases': [], 'templates': {},
               'binary': str(a.prior_tracer/'binaries/fixed-mc-f7'), 'binary_sha256': sha(a.prior_tracer/'binaries/fixed-mc-f7'),
               'scope': 'Exact prior physical releases; archived same-core F32 baseline, reconstructed old and repaired geometry. All stop at Dec5 00Z without extrapolation. Full72/168h primary support in every case.'}
    for site, template in templates.items():
        for h in plan['phase_hours']:
            source = a.prior_tracer/template.format(h=h)
            original = json.loads(source.read_text())
            receipt['templates'][str(source)] = sha(source)
            for mode, seeds in [('diffusive', plan['seeds']), ('advection', [2027])]:
                for seed in seeds:
                    for branch in ['archived', 'reconstructed', 'repaired']:
                        spec = copy.deepcopy(original)
                        spec.update(seed=seed, end=min(END, spec['start']+336*3600), track_gate=True,
                                    network_dispersion=50 if mode == 'diffusive' else 0,
                                    mesh_diffusivity=1.1 if mode == 'diffusive' else 0,
                                    node_diffusivity=mode == 'diffusive', storage=True,
                                    plan_sha256=receipt['plan_sha256'])
                        for mesh in spec['meshes']:
                            reach = mesh['id']
                            root = a.branches/branch
                            g = json.loads((root/'geometry'/(reach+'.json')).read_text())
                            joins = [k for k in g['edges'] if k != 'open']
                            mesh.update(geometry=g, days=[str(f) for f in sorted((root/reach).glob('*.fdf'))],
                                        open=g['edges'].get('open', []),
                                        handoff=[[*e, k] for k, target in enumerate(joins) for e in g['edges'][target]], handoff_to=joins)
                        name = f'{site}-{h:02}-{mode}-{seed}-{branch}'
                        out = a.out/(name+'.json')
                        out.write_text(json.dumps(spec, separators=(',', ':'), allow_nan=False)+'\n')
                        receipt['cases'].append({'name': name, 'file': str(out), 'sha256': sha(out), 'site': site,
                                                 'phase_hour': h, 'mode': mode, 'seed': seed, 'branch': branch,
                                                 'start': spec['start'], 'end': spec['end'], 'duration_h': (spec['end']-spec['start'])/3600,
                                                 'release': spec['release']})
    (a.out/'receipt.json').write_text(json.dumps(receipt, indent=2, allow_nan=False)+'\n')
    print(json.dumps({'cases': len(receipt['cases']), 'binary_sha256': receipt['binary_sha256'], 'receipt_sha256': sha(a.out/'receipt.json')}))


if __name__ == '__main__':
    main()
