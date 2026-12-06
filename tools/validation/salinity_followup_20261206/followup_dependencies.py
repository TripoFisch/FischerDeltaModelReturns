"""Extract only hash-pinned prerequisites from the existing public T11 archive."""
from pathlib import Path, PurePosixPath
import tarfile

from followup_common import read, sha


def extract_prior(archive_path, reference_path, destination):
    reference, destination = read(reference_path), Path(destination).resolve()
    archive_path = Path(archive_path)
    if archive_path.stat().st_size != reference['archive_bytes'] or sha(archive_path) != reference['archive_sha256']:
        raise ValueError('wrong prior archive')
    selected = reference['selected_members']
    with tarfile.open(archive_path) as archive:
        members = archive.getmembers()
        indexed = {member.name: member for member in members}
        if len(indexed) != len(members):
            raise ValueError('duplicate prior archive member')
        raw = archive.extractfile('reproduction-manifest.json').read()
        import hashlib
        import json
        if hashlib.sha256(raw).hexdigest() != reference['manifest_sha256']:
            raise ValueError('prior archive manifest differs')
        manifest = json.loads(raw)
        for name, expected in selected.items():
            member = indexed[name]
            relative = PurePosixPath(expected['destination'])
            if not member.isfile() or member.size >= 8_000_000 or relative.is_absolute() or '..' in relative.parts or '\\' in str(relative):
                raise ValueError('unsafe prerequisite member')
            if manifest['members'][name] != {k: expected[k] for k in ('bytes', 'sha256')}:
                raise ValueError('reference and prior manifest disagree')
            data = archive.extractfile(member).read()
            if len(data) != expected['bytes'] or hashlib.sha256(data).hexdigest() != expected['sha256']:
                raise ValueError('prerequisite content differs')
            path = destination / relative
            if not path.resolve().is_relative_to(destination):
                raise ValueError('unsafe extraction destination')
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as stream:
                stream.write(data)
    return len(selected)
