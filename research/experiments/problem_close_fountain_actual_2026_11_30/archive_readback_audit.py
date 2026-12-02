"""Read-only member-by-member verification of lossless publication archives."""
from pathlib import Path, PurePosixPath
import hashlib
import json
import tarfile

BASE = Path('/workspace/scratch/2c1bbb32384d')
HERE = BASE / 'problem-close-fountain-independent'
PUBLISHED = BASE / 'nex-limit50-docs/research/experiments/problem_close_fountain_actual_2026_11_30'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def check_manifest(path):
    manifest = json.loads(path.read_text())
    archive = path.parent / manifest['archive']
    assert archive.stat().st_size == manifest['archive_bytes']
    assert sha(archive.read_bytes()) == manifest['archive_sha256']
    inventory = {m['member']: m for m in manifest['members']}
    assert len(inventory) == len(manifest['members']) == manifest['member_count']
    verified = []
    with tarfile.open(archive, mode='r:*') as reader:
        members = reader.getmembers()
        assert len(members) == len(inventory)
        assert {m.name for m in members} == set(inventory)
        for member in members:
            name = PurePosixPath(member.name)
            assert member.isfile() and not name.is_absolute() and '..' not in name.parts
            assert member.mode == 0o644 and member.uid == member.gid == member.mtime == 0
            expected = inventory[member.name]
            raw = reader.extractfile(member).read()
            original = Path(expected['original_path'])
            assert len(raw) == member.size == expected['bytes']
            assert sha(raw) == expected['sha256']
            assert original.read_bytes() == raw
            verified.append({'member': member.name, 'bytes': len(raw), 'sha256': sha(raw), 'exact_original_content_equal': True})
    assert sum(x['bytes'] for x in verified) == manifest['original_content_bytes']
    return {'manifest': str(path), 'manifest_sha256': sha(path.read_bytes()), 'archive': str(archive), 'archive_sha256': manifest['archive_sha256'], 'member_count': len(verified), 'original_content_bytes': sum(x['bytes'] for x in verified), 'all_regular_members_safe': True, 'all_member_bytes_exact_original': True, 'header_metadata_only_normalized': True, 'members': verified}


if __name__ == '__main__':
    results = {name: check_manifest(PUBLISHED / f'{name}.data.manifest.json') for name in ('author', 'independent', 'root')}
    report = {'verdict': 'PASS', 'audit_script_sha256': sha(Path(__file__).read_bytes()), 'archives': results, 'scope': 'Tar members read directly without filesystem extraction. Every regular member compared byte-for-byte with the named original path and manifest hash. Physical timestamp/content fields and database/sidecar bytes are unchanged; only tar headers are normalized.'}
    output = HERE / 'publication-run-archives-audit.json'
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({'path': str(output), 'sha256': sha(output.read_bytes()), 'member_counts': {k: v['member_count'] for k, v in results.items()}, 'total_original_bytes': sum(v['original_content_bytes'] for v in results.values())}))
