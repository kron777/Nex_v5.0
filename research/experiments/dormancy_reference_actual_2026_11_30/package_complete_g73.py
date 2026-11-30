"""Seal original G73 evidence without modifying any input or opening SQLite."""
from pathlib import Path, PurePosixPath
import hashlib
import json
import os
import shutil
import subprocess
import tarfile
from datetime import datetime, timezone

BASE = Path('/workspace/scratch/25c5ad78cfdc')
HERE = Path(__file__).resolve().parent
PAYLOAD = HERE / 'payload'
HEAD = '997d8dac1a2272ba2a8219f2a966a1bda84abba8'
FROZEN = '5f261fe8dee63e601b784c91fed5f474c0443db6443fa2eedf713f94063dba61'
RUNTIME = BASE / 'g73-review/runtime'
PREFIX = 'NEX_DORMANCY_REFERENCE_CANONICAL_ACTUAL_2026-11-30'
ARCHIVE = HERE / 'nex-dormancy-reference-canonical-actual-20261130.tar.xz'
ROOTS = {
    'author': BASE / 'g73-author',
    'root': BASE / 'g73-root',
    'independent': BASE / 'g73-review',
    'protocol': BASE / 'g73-protocol-review',
}
SKIP_DIRS = {'runtime', 'runtime.git', 'runtime-git', '.git', '__pycache__', 'canonical-audit-copies'}


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def file_record(path):
    return {'bytes': path.stat().st_size, 'sha256': sha_bytes(path.read_bytes())}


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)
        stream.write('\n')


def selected_files(root):
    answer = []
    for current, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(names):
            path = Path(current) / name
            assert not path.is_symlink(), path
            assert path.is_file(), path
            answer.append(path)
    return answer


def copy_exact(source, destination):
    assert not destination.exists()
    destination.parent.mkdir(parents=True, exist_ok=True)
    before = file_record(source)
    shutil.copyfile(source, destination)
    assert file_record(source) == before == file_record(destination)
    return before


def main():
    assert not PAYLOAD.exists() and not ARCHIVE.exists()
    PAYLOAD.mkdir()
    results = {
        'author': json.loads((ROOTS['author'] / 'result.json').read_text()),
        'root': json.loads((ROOTS['root'] / 'result.json').read_text()),
        'independent': json.loads((ROOTS['independent'] / 'independent.results.json').read_text()),
    }
    for result in results.values():
        assert result['runtime_head'] == HEAD and result['script_sha256'] == FROZEN
    assert all(result['source_pins'] == results['author']['source_pins'] for result in results.values())
    assert all(result['imported_runtime_sources'] == results['author']['imported_runtime_sources'] for result in results.values())

    original_files = {}
    selected_by_owner = {}
    for owner, source_root in ROOTS.items():
        files = selected_files(source_root)
        selected_by_owner[owner] = [str(path) for path in files]
        for path in files:
            relative = path.relative_to(source_root)
            destination = PAYLOAD / owner / relative
            original_files[str(path)] = {'packaged_as': destination.relative_to(PAYLOAD).as_posix(), **copy_exact(path, destination)}

    # Preserve exact source bytes for the full union of named pins and actual imports.
    named = results['author']['source_pins']
    imported = results['author']['imported_runtime_sources']
    source_union = sorted(set(named) | set(imported))
    source_receipt = []
    for relative in source_union:
        data = subprocess.check_output(['git', '-C', str(RUNTIME), 'show', f'{HEAD}:{relative}'])
        blob = subprocess.check_output(['git', '-C', str(RUNTIME), 'rev-parse', f'{HEAD}:{relative}'], text=True).strip()
        source_path = RUNTIME / relative
        assert data == source_path.read_bytes()
        digest = sha_bytes(data)
        if relative in named:
            assert digest == named[relative]
        if relative in imported:
            assert digest == imported[relative]['sha256'] and blob == imported[relative]['git_blob']
            assert imported[relative]['exact_head_bytes_equal'] is True
        destination = PAYLOAD / 'source/runtime' / relative
        copy_exact(source_path, destination)
        source_receipt.append({'path': relative, 'bytes': len(data), 'sha256': digest,
                               'git_blob': blob, 'named_pin': relative in named, 'actual_import': relative in imported})
    save(PAYLOAD / 'source/runtime-union-receipt.json', {
        'head': HEAD, 'named_pins': len(named), 'actual_imports': len(imported),
        'intersection': len(set(named) & set(imported)), 'union': len(source_union),
        'all_source_bytes_equal_exact_git_objects': True, 'files': source_receipt})

    helper = Path(results['author']['helper_dependency']['path'])
    assert file_record(helper)['sha256'] == results['author']['helper_dependency']['sha256']
    destination = PAYLOAD / 'source/dependencies' / helper.name
    original_files[str(helper)] = {'packaged_as': destination.relative_to(PAYLOAD).as_posix(), **copy_exact(helper, destination)}
    copy_exact(Path(__file__), PAYLOAD / 'packaging/package_complete_g73.py')

    # Copies used only for canonical audit are duplicated evidence, not separate runs.
    copy_exclusions = []
    original_data = {'author': ROOTS['author'] / 'evidence/data',
                     'root': ROOTS['root'] / 'evidence/data',
                     'independent': ROOTS['independent'] / 'run-data/data'}
    for owner, source_data in original_data.items():
        copy_root = ROOTS['independent'] / 'canonical-audit-copies' / owner
        assert {p.name for p in copy_root.iterdir()} == {p.name for p in source_data.iterdir()}
        for copy_path in sorted(copy_root.iterdir()):
            assert copy_path.is_file() and not copy_path.is_symlink()
            original = source_data / copy_path.name
            assert file_record(copy_path) == file_record(original)
            copy_exclusions.append({'excluded_audit_copy': str(copy_path),
                'identical_retained_original': str(original),
                'retained_original_packaged_as': original_files[str(original)]['packaged_as'],
                **file_record(copy_path)})
    save(PAYLOAD / 'EXCLUSIONS.json', {
        'runtime_checkouts_excluded': [str(ROOTS[x] / 'runtime') for x in ('author', 'root', 'independent')],
        'private_git_metadata_excluded': [str(ROOTS['author'] / 'runtime.git'),
            str(ROOTS['root'] / 'runtime.git'), str(ROOTS['root'] / 'runtime-git'),
            str(ROOTS['independent'] / 'runtime-git')],
        'all_named_source_pins_and_actual_imports_included_as_exact_source_files': True,
        'duplicate_audit_copies_excluded': copy_exclusions,
        'reason': 'Canonical audit copies are byte-identical to included original stores and sidecars; all copy-audit receipts and before/after inventories are retained.',
        'no_runtime_or_private_git_contents_included': True,
        'raw_receipts_preserve_original_path_strings_and_git_pointer_hashes': True,
        'no_payload_redaction_or_clock_suppression': True})

    review = json.loads((ROOTS['independent'] / 'independent-complete-review.v2.json').read_text())
    coverage = []
    for pair in review['pairwise_comparisons']:
        left, right = pair['pair']
        files = {}
        for kind, suffix, count in [('raw', 'raw-differences.json', pair['raw_difference_entries']),
                                   ('root_remapped', 'root-remapped-differences.json', pair['after_literal_root_remapping_differing_leaves']),
                                   ('classified', 'classified-differences.v2.json', pair['after_literal_root_remapping_differing_leaves'])]:
            path = PAYLOAD / 'independent' / f'{left}-{right}.{suffix}'
            data = json.loads(path.read_text())
            entries = data if isinstance(data, list) else data['differences']
            assert len(entries) == count, (path, len(entries), count)
            files[kind] = {'path': path.relative_to(PAYLOAD).as_posix(), 'entries': len(entries), **file_record(path)}
        coverage.append({'pair': pair['pair'], 'files': files,
                         'categories': pair['categories'], 'unexplained': pair['unexplained_differences']})
    save(PAYLOAD / 'RAW_DIFFERENCE_COVERAGE.json', {
        'pairs': coverage, 'all_three_complete_raw_receipts_included': True,
        'all_six_original_databases_and_sidecars_per_run_included': True,
        'complete_audit_history_included': True,
        'first_checker_failure_and_both_checker_sources_included': True,
        'no_full_receipt_byte_equality_claim': True,
        'semantic_projection_is_explicitly_narrower_than_full_receipts': True})

    save(PAYLOAD / 'ORIGINAL_INPUTS.json', {
        'source_commit': HEAD, 'frozen_instrument_sha256': FROZEN,
        'author_freeze': 'Author explicitly confirmed inputs frozen and all owners closed before packaging.',
        'original_files': original_files,
        'all_original_files_copied_byte_for_byte': True})
    with (PAYLOAD / 'README.md').open('x', encoding='utf-8') as stream:
        stream.write('''# G73 actual canonical reference-to-dormancy evidence\n\nThis package preserves three complete successful standalone executions of frozen instrument `5f261fe8dee63e601b784c91fed5f474c0443db6443fa2eedf713f94063dba61` on exact runtime #505 `997d8dac1a2272ba2a8219f2a966a1bda84abba8`. See `independent/README.md` and `independent/independent-complete-review.v2.json` for results and boundaries.\n\n`author/`, `root/` and `independent/` retain original raw results, execution receipts, six original closed databases each, their real sidecars, complete observer records and integrity evidence. `protocol/` preserves the accepted source protocol and its source review. `source/runtime/` includes every file in the named-pin/actual-import union, checked against exact Git objects. The unchanged executable containment dependency is included separately.\n\nAll three complete pairwise raw, root-remapped and classified difference files are preserved. The first comparison-checker coverage failure, original checker and additive corrected checker remain; the second checker depends on the first. The source review README explains the validated SQLite initializer-clock correction. Raw clocks were not suppressed, and no full receipt equality or full normalized digest is claimed.\n\n`EXCLUSIONS.json` explicitly excludes runtime checkouts, private Git metadata and duplicate canonical-audit copies. Audit-copy receipts and inventories remain, and every excluded copy is byte-identical to its included original store/sidecar. No unique fixture evidence is dropped. Paths inside original receipts remain literal historical execution paths; this archive is an evidence packet, not a promise that those paths exist on another host.\n\nThis is direct raw canonical component evidence qualified by known G77; it does not establish normal wrapped boot reachability. No scheduler, wake, retriever, Fountain, HTTP, real-model, native-browser or live-host execution is claimed. Authority and policy remain unchanged. Publication and full-suite CI are separate.\n''')

    # Recheck all selected input membership and bytes after copying.
    for owner, root in ROOTS.items():
        assert selected_by_owner[owner] == [str(path) for path in selected_files(root)]
    for path, record in original_files.items():
        assert file_record(Path(path)) == {key: record[key] for key in ('bytes', 'sha256')}
    files = {p.relative_to(PAYLOAD).as_posix(): file_record(p) for p in sorted(PAYLOAD.rglob('*')) if p.is_file()}
    assert not any(any(part in SKIP_DIRS - {'runtime'} for part in PurePosixPath(name).parts) for name in files)
    save(PAYLOAD / 'MANIFEST.json', {
        'source_commit': HEAD, 'manifest_self_excluded': True,
        'files': files, 'file_count': len(files), 'total_bytes': sum(item['bytes'] for item in files.values()),
        'full_raw_evidence_preserved': True,
        'scope': 'Exact bytes of every payload file except this self-referential manifest; the archive readback separately hashes this manifest too.'})

    with tarfile.open(ARCHIVE, 'x:xz') as archive:
        for path in sorted(PAYLOAD.rglob('*')):
            if path.is_file():
                archive.add(path, arcname=PREFIX + '/' + path.relative_to(PAYLOAD).as_posix(), recursive=False)
    expected = {PREFIX + '/' + p.relative_to(PAYLOAD).as_posix(): file_record(p)
                for p in PAYLOAD.rglob('*') if p.is_file()}
    readback = {}
    with tarfile.open(ARCHIVE, 'r:xz') as archive:
        for member in archive:
            name = PurePosixPath(member.name)
            assert member.isfile() and not member.issym() and not member.islnk()
            assert not name.is_absolute() and '..' not in name.parts and member.name not in readback
            with archive.extractfile(member) as stream:
                data = stream.read()
            readback[member.name] = {'bytes': len(data), 'sha256': sha_bytes(data)}
    assert readback == expected
    for path, record in original_files.items():
        assert file_record(Path(path)) == {key: record[key] for key in ('bytes', 'sha256')}
    save(HERE / 'archive-full-member-readback.json', {
        'status': 'PASS', 'archive': {'path': str(ARCHIVE), **file_record(ARCHIVE)},
        'member_count': len(readback), 'all_members_read_to_end_and_matched': True,
        'only_safe_regular_unique_members': True, 'every_member': readback,
        'all_original_input_bytes_unchanged_after_archiving': True,
        'no_SQLite_open_or_fixture_execution_during_packaging': True})
    save(HERE / 'sealed-checkpoint.json', {
        'sealed_at_utc': datetime.now(timezone.utc).isoformat(), 'status': 'SEALED',
        'archive': {'path': str(ARCHIVE), **file_record(ARCHIVE)},
        'payload_manifest': file_record(PAYLOAD / 'MANIFEST.json'),
        'full_member_readback': file_record(HERE / 'archive-full-member-readback.json'),
        'source_union_files': len(source_union), 'named_pins': len(named), 'actual_imports': len(imported),
        'members': len(readback), 'excluded_duplicate_audit_copy_files': len(copy_exclusions),
        'source_and_execution_inputs_unchanged': True,
        'root_publication_and_CI_are_separate': True})
    print(json.dumps(json.loads((HERE / 'sealed-checkpoint.json').read_text()), indent=2))


if __name__ == '__main__':
    main()
