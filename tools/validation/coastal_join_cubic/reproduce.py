"""Verify all public payload hashes then independently audit every physical time."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path);a=p.parse_args();root=a.root.resolve()
    manifest=json.loads((root/'manifest.json').read_text())
    assert manifest['admitted'] is False
    for name,item in manifest['files'].items():
        path=(root/name).resolve()
        if not path.is_relative_to(root):raise ValueError('Unsafe payload path')
        data=path.read_bytes()
        if len(data)!=item['bytes'] or hashlib.sha256(data).hexdigest()!=item['sha256']:raise ValueError('Payload mismatch: '+name)
    print(json.dumps({'verified_payloads':len(manifest['files']),'admitted':False}),flush=True)
    script=root/'source/tools/validation/coastal_current_contest/audit_cubic_full_postmortem.py'
    subprocess.run([sys.executable,str(script),str(root/'compact-inputs'),str(root/'records/full-postmortem1'),
        str(root/'reproduced-full-physical-audit.json')],check=True)
    budget=root/'source/tools/validation/coastal_current_contest/additive_budget.py'
    subprocess.run([sys.executable,str(budget),str(root/'compact-inputs'),str(root/'records/full-postmortem1'),
        str(root/'records/reference-budget'),str(root/'reproduced-additive-budget')],check=True)


if __name__=='__main__':main()
