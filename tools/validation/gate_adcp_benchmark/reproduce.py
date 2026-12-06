"""Offline standard-library audit of retained Gate ADCP evidence and arithmetic."""
import hashlib
import json
from collections import Counter
from pathlib import Path

from check_snapshot import run as check_snapshot


def reproduce(base):
    manifest=json.loads((base/'evidence'/'manifest.json').read_text())
    for row in manifest['files']:
        name=row['file'];relative=Path(name)
        if relative.is_absolute() or '..' in relative.parts:raise ValueError('unsafe evidence path')
        data=(base/relative).read_bytes()
        if len(data)>=8_000_000:raise ValueError('public artifact exceeds bound')
        if len(data)!=row['bytes'] or hashlib.sha256(data).hexdigest()!=row['sha256']:
            raise ValueError('payload mismatch: '+name)
    evidence=base/'evidence'
    summary=json.loads((evidence/'parsed-summary.json').read_text())
    results=json.loads((evidence/'results.json').read_text())
    independent=json.loads((evidence/'independent-check.json').read_text())
    receipts={r['name']:r for r in json.loads((evidence/'usgs-download-receipt.json').read_text())}
    assert len(summary['files'])==59 and not summary['failures'] and independent['passed']
    for row in summary['archives']:
        assert row['sha256']==receipts[row['name']]['sha256'] and row['bytes']==receipts[row['name']]['bytes']
    raw={r['member']:r for r in independent['files']}
    for row in summary['files']:
        assert row['sha256']==raw[row['member']]['sha256']
        for key in ('ensembles','bins','finite_horizontal_bins','discharge_sentinel_bins'):
            assert row['counts'][key]==raw[row['member']][key]
        assert 'sum' not in row['discharge_export_rows']['measured_middle']
    for campaign in results['campaigns']:
        counts=Counter()
        for row in summary['files']:
            if row['archive']==campaign['archive']:counts.update(row['counts'])
        assert dict(counts)==campaign['counts']
    audit=json.loads((evidence/'raw-clock-audit.json').read_text())
    assert sum(audit['cross_file_exact_duplicate_counts'].values())==1335
    for row in audit['files']:
        assert row['ensembles']==raw[row['member']]['ensembles']
    snapshot_check=check_snapshot(evidence)
    assert snapshot_check==json.loads((evidence/'snapshot-independent-check.json').read_text())
    assert (evidence/'snapshot-results.json').read_bytes()==(evidence/'snapshot-results-before-finite-check.json').read_bytes()
    original_check=json.loads((evidence/'snapshot-originals-check.json').read_text())
    assert original_check['passed'] and original_check['pairs']==snapshot_check['pairs']
    assert results['strict_matched_model_scored_pairs']==0 and results['conditional_snapshot_scored_pairs']==9858
    return {'passed':True,'verified_files':len(manifest['files']),'original_usgs_members':59,
            'exported_ensembles':sum(r['counts']['ensembles'] for r in summary['files']),
            'exported_bins':sum(r['counts']['bins'] for r in summary['files']),
            'conditional_snapshot':snapshot_check,
            'scope':'Original USGS/member hashes and independent receipts verified; public snapshot operator/all metric arithmetic recomputed. Full original decode requires original archives; source extraction audit is retained, not rerun offline.'}


if __name__=='__main__':print(json.dumps(reproduce(Path(__file__).resolve().parent),indent=2))
