"""Read-only review of the explicitly identified §200 publication tree."""
from pathlib import Path
import datetime
import difflib
import hashlib
import json
import re
import subprocess

WORK = Path('/workspace/scratch/631c82be7ffd')
REPO = WORK / 'nex-publication'
OUT = WORK / 'section200-review'
PARENT = '83f38985c850f9d4f981c6411be680a32137d4cf'
BASE_TREE = '05ec3270dcb62b3d37c5fa6ab3d4af4fa4c2ee82'
TREE = '9f12d83c95f656e21e699918e02905eab66c68b9'
OLD = Path('/workspace/scratch/2c1bbb32384d')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=REPO)


def entries(ref):
    result = {}
    for item in git('ls-tree', '-rz', '--full-tree', ref).split(b'\0'):
        if not item:
            continue
        metadata, path = item.split(b'\t', 1)
        mode, kind, sha = metadata.decode().split()
        result[path.decode()] = {'mode': mode, 'type': kind, 'sha': sha}
    return result


def digest(data):
    return hashlib.sha256(data).hexdigest()


def blob(path, tree=TREE):
    return git('show', tree + ':' + path)


metadata = json.loads((WORK / 'remote-recovery.json').read_text())
assert metadata['pr']['head'] == PARENT
assert metadata['commit']['sha'] == PARENT
assert metadata['commit']['tree']['sha'] == BASE_TREE
assert not metadata['tree']['truncated']
# This connector response labels its top-level tree SHA with the requested
# commit ID. Use the independently supplied commit.tree SHA and every tree
# entry, rather than treating that request-ref label as a tree object ID.
assert metadata['tree']['sha'] in (PARENT, BASE_TREE)
before = entries(PARENT)
candidate = entries(TREE)
remote = {
    item['path']: {key: item[key] for key in ('mode', 'type', 'sha')}
    for item in metadata['tree']['tree']
    if item['type'] != 'tree'
}
assert before == remote
assert git('rev-parse', 'HEAD').decode().strip() == PARENT
assert git('rev-parse', 'HEAD^{tree}').decode().strip() == BASE_TREE

index = {}
for item in git('ls-files', '--stage', '-z').split(b'\0'):
    if not item:
        continue
    header, path = item.split(b'\t', 1)
    mode, sha, stage = header.decode().split()
    assert stage == '0'
    index[path.decode()] = {'mode': mode, 'type': 'blob', 'sha': sha}
assert index == candidate
assert git('diff', '--name-only') == b''
whitespace = subprocess.run(
    ['git', 'diff', '--cached', '--check'], cwd=REPO,
    text=True, capture_output=True,
)
assert whitespace.returncode == 0

deleted = sorted(set(before) - set(candidate))
changed = sorted(path for path in before if candidate.get(path) != before[path])
added = sorted(set(candidate) - set(before))
docs = sorted([
    'INDEX.md', 'NEX_5.0_DEVELOPMENT_MANUAL_CLAUDE_HANDOFF_2026-11-27.txt',
    'NEX_PHASE0_VERIFIED_DEFECT_BACKLOG_2026-11-27.md',
    'PHASE0_HANDOFF.md', 'docs/nex manual.txt',
])
assert not deleted
assert changed == docs
assert (len(before), len(candidate), len(added)) == (1323, 1421, 98)
assert all(path.startswith('research/') for path in added)

manifest = json.loads((OLD / 'problem-close-fountain-publication/immutable-upload-manifest.json').read_text())
immutable = []
for item in manifest['files']:
    data = blob(item['path'])
    actual = {
        'path': item['path'], 'bytes': len(data),
        'sha256': digest(data), 'git_blob': candidate[item['path']]['sha'],
    }
    assert (actual['bytes'], actual['sha256'], actual['git_blob']) == (
        item['bytes'], item['sha256'], item['blob_sha'],
    )
    immutable.append(actual)
assert len(immutable) == 87
index_bytes = blob('INDEX.md')
assert index_bytes == blob('NEX_5.0_DEVELOPMENT_MANUAL_CLAUDE_HANDOFF_2026-11-27.txt')

doc_audits = []
for path in docs:
    old, new = blob(path, PARENT).decode(), blob(path).decode()
    old_lines, new_lines = old.splitlines(True), new.splitlines(True)
    operations = []
    for operation, a, b, c, d in difflib.SequenceMatcher(
        None, old_lines, new_lines, autojunk=False,
    ).get_opcodes():
        if operation == 'equal':
            continue
        operations.append({
            'operation': operation, 'prior_lines': [a + 1, b],
            'candidate_lines': [c + 1, d],
            'prior_text': ''.join(old_lines[a:b]),
            'candidate_text': ''.join(new_lines[c:d]),
        })
        if operation in ('delete', 'replace'):
            assert b <= 300, (path, operation, a, b)
        if operation == 'insert':
            assert a == len(old_lines), (path, operation, a, len(old_lines))
    parallel = []
    for match in re.finditer(r'^## Parallel G-(?:74|81|54/G-75|55)[^\n]*$', old, re.M):
        end = old.find('\n## ', match.end())
        end = len(old) if end < 0 else end
        section = old[match.start():end]
        assert section in new
        parallel.append({
            'heading': match.group(), 'bytes': len(section.encode()),
            'sha256': digest(section.encode()), 'unchanged': True,
        })
    doc_audits.append({
        'path': path, 'before_sha256': digest(old.encode()),
        'after_sha256': digest(new.encode()),
        'complete_change_blocks': operations,
        'concurrent_addenda': parallel,
    })

protocol_path = 'research/NEX_REANIMATION_FULL_RETRIEVAL_NEXT_PROTOCOL_2026-11-30.md'
protocol = blob(protocol_path)
assert digest(protocol) == '82eb42d5e7b99b8953c76dd7e47a2e188bedf7dca9ddc2f6faabb416b0ccad1a'
protocol_files = []
for path in added:
    if not path.startswith('research/experiments/reanimation_full_retrieval_protocol_2026_11_30/'):
        continue
    name = Path(path).name
    folder = 'g80-full-retrieval-protocol-independent' if name == 'independent-source-pin-verification.json' else 'next-g80-actual-protocol'
    original = OLD / folder / name
    data = blob(path)
    assert data == original.read_bytes()
    protocol_files.append({
        'path': path, 'source': str(original), 'bytes': len(data),
        'sha256': digest(data), 'source_exact': True,
    })
assert len(protocol_files) == 9

report_path = 'research/NEX_PROBLEM_CLOSE_FOUNTAIN_ACTUAL_2026-11-30.md'
report = blob(report_path).decode()
assert 'with ID/title/description/observations; the method returned only ID/title/description' in report
assert 'earlier verified publication `ae34b1c6`' in report
assert 'has been source-reviewed and assigned' in report
assert 'no actual G-80 result is claimed' in report
assert 'All six closed stores and 121 logical tables in each run (18 stores across the three runs)' in index_bytes.decode()
assert 'current evidence extends through §182' not in index_bytes.decode()
assert 'see the current evidence checkpoint at the top of this INDEX' in index_bytes.decode()
handoff_intro = blob('PHASE0_HANDOFF.md').decode().split('## Read these together')[0]
assert 'The next distinct full-retrieval G-80 source protocol is source-reviewed and assigned for implementation' in handoff_intro
links = []
for target in re.findall(r'\]\(([^)]+)\)', report):
    if '://' in target:
        continue
    resolved = (Path(report_path).parent / target).as_posix()
    exists = resolved in candidate or any(path.startswith(resolved.rstrip('/') + '/') for path in candidate)
    assert exists
    links.append({'target': target, 'exists_in_candidate': exists})

result = {
    'schema': 'nex.phase0.section200-exact-candidate-review.v1',
    'reviewer': '/root/recover_latest_nex',
    'reviewed_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'verdict': 'PASS_FOR_ADDITIVE_RESEARCH_AND_DOCUMENTATION_PUBLICATION',
    'candidate_tree': TREE, 'parent_commit': PARENT, 'parent_tree': BASE_TREE,
    'scope': 'Read-only Git/index/tree/content/hash review against saved complete remote API tree. No experiment, application, test-suite or research observer rerun. Review files saved outside candidate; index/worktree not edited. Not authority for merge/deploy, runtime activation, policy or Gate0. Does not establish live remote head beyond saved retrieval.',
    'remote_snapshot_retrieved_at': metadata['retrieved_at'],
    'remote_tree_response_sha_qualification': 'Top-level tree response SHA equals the requested commit. Actual commit.tree SHA and all complete tree entries match the local reconstructed parent.',
    'remote_tree_equals_local_parent': True,
    'staged_index_equals_candidate_tree': True, 'worktree_equals_staged': True,
    'whitespace_check': {'exit_code': whitespace.returncode, 'stdout': whitespace.stdout, 'stderr': whitespace.stderr},
    'preservation': {
        'prior_paths': len(before), 'candidate_paths': len(candidate),
        'retained': len(before), 'deleted': deleted,
        'modified_existing': changed, 'added_research_paths': added,
        'all_other_prior_blobs_and_modes_unchanged': True,
    },
    'immutable_manifest_files': immutable, 'all87_manifest_files_exact': True,
    'mirror_exact': True, 'mirror_git_blob': candidate['INDEX.md']['sha'],
    'manual_integration_audits': doc_audits,
    'report': {
        'path': report_path, 'bytes': len(report.encode()),
        'sha256': digest(report.encode()), 'git_blob': candidate[report_path]['sha'],
        'relative_links': links, 'factual_query_projection_corrected': True,
        'earlier_CI_head_label_corrected': True,
        'next_protocol_status_current_and_no_runtime_result_claimed': True,
        'original_report_changes_limited_to_previously_identified_corrections': True,
    },
    'g80_protocol': {
        'path': protocol_path, 'bytes': len(protocol), 'sha256': digest(protocol),
        'source_exact': True, 'nine_copied_review_files': protocol_files,
        'status': 'Protocol accepted and implementation assigned in current handoff. Frozen artifact preserves original source-only scope and claims no runtime result.',
    },
    'review_issues_resolved': [
        'S200-REVIEW-1 six stores per run and18 total',
        'S200-REVIEW-2 earlier verified publication CI label',
        'S200-REVIEW-3 actual next protocol status',
        'S200-REVIEW-4 stale182 footer',
        'S200-REVIEW-5 query fourth column versus final method projection',
        'handoff first-read status reconciled to accepted/assigned',
    ],
    'evidence_basis': ['pending-section200-source-review.json', 'pending-section200-source-addendum.json', 'exact candidate blob contents and saved complete remote tree'],
    'limits': [
        'New-tree full-suite CI is not claimed; prior CI receipts retain their exact revisions.',
        'Original experiment and model outcomes remain supported by preserved original receipts and prior independent audits. This review rechecked a named saved-raw projection without rerunning experiments.',
        'Approval applies only to this tree. A later additive review-receipt insertion can be verified as a separate delta.',
    ],
}
path = OUT / 'section200-exact-candidate-review.json'
path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
print(json.dumps({
    'verdict': result['verdict'], 'candidate_tree': TREE,
    'parent_commit': PARENT, 'retained': len(before),
    'unchanged_existing': len(before) - len(changed), 'changed_docs': len(changed),
    'added_research_files': len(added), 'immutable87_exact': True,
    'review_path': str(path), 'review_bytes': path.stat().st_size,
    'review_sha256': digest(path.read_bytes()),
}, indent=2))
