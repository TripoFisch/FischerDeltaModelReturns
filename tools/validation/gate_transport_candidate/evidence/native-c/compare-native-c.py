from pathlib import Path
import hashlib,json
root=Path('/srv/fdmr-compute/research/gate-transport-candidate-20261206a')
a=(root/'baseline-identity-c.csv').read_bytes();b=(root/'candidate-identity-c.csv').read_bytes()
receipt={'passed':a==b,'baseline_sha256':hashlib.sha256(a).hexdigest(),'candidate_sha256':hashlib.sha256(b).hexdigest(),'bytes':len(a),'records':len(a.splitlines()),'scope':'85 public-API dynamic steps; every exported floating-point state and per-layer port budget compared bitwise; no full coupled matrix run'}
with (root/'identity-receipt-c.json').open('x') as f:json.dump(receipt,f,indent=2)
print(json.dumps(receipt));assert receipt['passed']
