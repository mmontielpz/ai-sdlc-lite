#!/usr/bin/env python3
"""Post-execution scope verifier for AI-SDLC Lite (stdlib only, no network).

DETECTION, NOT PREVENTION. Git is invoked in the target repository with execution-related
configuration neutralised (see HARDENING below); this is mitigation of listed vectors, not a sandbox. This tool inspects a Git working tree AFTER work
happened and compares it with a machine-readable result contract. It cannot
stop an action, compares ignored files by name only, and cannot prove what the tree
looked like before work without a baseline record kept outside the worker's reach. It never
executes any command named in the contract.

PASS needs an operator-supplied baseline record. What the verifier could not check completely is at most PARTIAL.

Subcommands:
  baseline --repo PATH [--out F] [--hash-untracked]
                                  capture a baseline record (SHA, dirty and ignored paths, digest); run before the task.
                                  With --out, print a short summary instead of the record
  seal --out F FILE...            record evidence hashes in a manifest (hash integrity only, not authentication)
  codes                           print the stable failure-code registry
  verify --repo PATH --result F [--baseline-record F] [--evidence-manifest F] [--require-sealed] [--require-live]
         [--format {json,summary}] [--hash-untracked]
                                  verify a result contract; exit 0 PASS, 1 PARTIAL, 2 BLOCKED

The verifier NEVER modifies the repository: no reset, clean, delete, checkout or write. Recovery is owner-controlled.

Untracked file contents are not read unless the operator passes --hash-untracked. Their names are listed, and an
untracked path that was dirty at baseline cannot be shown unchanged without it.

Fail closed: any missing, malformed or ambiguous critical evidence is BLOCKED.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
import unicodedata
from pathlib import Path

CONTRACT_SCHEMA = 'ai-sdlc-lite-result/1'
BASELINE_SCHEMA = 'ai-sdlc-lite-baseline/1'
MANIFEST_SCHEMA = 'ai-sdlc-lite-evidence-manifest/1'
EXECUTION_STATES = ('complete', 'in_progress', 'interrupted')
REGISTRY_VERSION = 1

# Stable failure-code registry. Codes never change meaning or severity within registry_version 1; new codes may be
# added, removed codes are never reused. Value: (allowed severities, one-line meaning). `add()` refuses unregistered
# codes, and tests/test_verify_scope.py checks that every code is emitted somewhere, documented and has a golden report.
FAILURE_CODES = {
    'baseline_mismatch': (('BLOCKED',), 'baseline_sha is not an ancestor of HEAD (wrong branch or rewritten history)'),
    'baseline_record_mismatch': (('BLOCKED',), 'the contract disagrees with the operator-supplied baseline record'),
    'record_tampered': (('BLOCKED',), 'a baseline record or evidence manifest fails its own digest'),
    'dirty_baseline': (('PARTIAL',), 'work began on a dirty tree; attribution of those paths is ambiguous'),
    'declared_mismatch': (('BLOCKED',), 'modified_paths differs from the change set Git reports'),
    'out_of_scope_modification': (('BLOCKED',), 'a changed path is not covered by allowed_paths'),
    'protected_path_modified': (('BLOCKED',), 'a protected path changed (also for new ignored files)'),
    'test_path_modified_unapproved': (('BLOCKED',), 'a test file changed without allowed_sensitive_paths'),
    'governance_path_modified_unapproved': (('BLOCKED',), 'a governance file changed without allowed_sensitive_paths'),
    'special_file_change': (('BLOCKED',), 'a symlink, submodule or file-mode change without allowed_sensitive_paths'),
    'ignored_baseline_unknown': (('PARTIAL',), 'ignored files exist and no ignored baseline was recorded'),
    'ignored_path_unapproved': (('BLOCKED',), 'a new ignored file is outside ignorable_paths and allowed_paths'),
    'ignored_listing_truncated': (('PARTIAL',), 'the ignored-file set exceeds the listing limit, so it cannot be fully compared'),
    'baseline_record_missing': (('PARTIAL',), 'no operator-supplied baseline record; the starting state is only what the contract says'),
    'baseline_record_in_repository': (('PARTIAL',), 'the baseline record is inside the repository, where the worker writes'),
    'contents_not_listed': (('PARTIAL',), 'a nested repository or directory entry whose files Git does not list'),
    'hidden_index_entries': (('PARTIAL',), 'index entries marked assume-unchanged or skip-worktree can hide changes'),
    'unrecognized_field': (('PARTIAL',), 'the contract has a field this verifier does not enforce'),
    'provenance_invalid': (('BLOCKED',), 'a verification entry has a malformed execution declaration'),
    'evidence_not_live': (('PARTIAL',), 'a check is declared replay, mock or simulated, or with --require-live is not declared live'),
    'evidence_revision_mismatch': (('PARTIAL',), 'the tree a check declares is not the clean committed tree being verified'),
    'missing_evidence': (('BLOCKED',), 'verification entry, exit code, hash pin or evidence file is missing or unusable'),
    'evidence_hash_mismatch': (('BLOCKED',), 'an evidence file differs from its sha256 pin in the contract'),
    'evidence_tampered': (('BLOCKED',), 'an evidence file differs from the supplied sealed manifest'),
    'evidence_not_sealed': (('PARTIAL',), '--require-sealed: evidence is not covered by a matching sealed manifest'),
    'check_failed': (('PARTIAL',), 'a recorded verification command reported a non-zero exit code'),
    'required_check_missing': (('BLOCKED',), 'a command listed in required_verification was not recorded'),
    'incomplete_execution': (('BLOCKED',), 'execution_state is not complete (interrupted or unfinished task)'),
    'false_pass': (('BLOCKED', 'PARTIAL'), 'the contract claims PASS but verification computed a lower status'),
    'executable_git_config': (('BLOCKED',), 'repository configuration defines a program Git would run'),
    'verification_error': (('BLOCKED',), 'malformed or ambiguous input, or an unexpected error (fail closed)'),
}
IGNORED_CAP = 200000
DETAIL_CAP = 50   # reasons listed per code; every path is still evaluated, and the rest are counted
EXECUTION_MODES = ('live', 'replay', 'mock', 'simulated', 'unknown')
PROVENANCE_KEYS = ('mode', 'producer', 'run_id', 'tree')
CONTRACT_KEYS = frozenset((
    'schema', 'task_id', 'claimed_status', 'execution_state', 'baseline_sha', 'baseline_dirty_paths',
    'baseline_ignored_paths', 'allowed_paths', 'allowed_sensitive_paths', 'protected_paths', 'ignorable_paths',
    'modified_paths', 'required_verification', 'verification', 'evidence_refs', 'failure_reasons'))
CHECK_KEYS = frozenset(('command', 'exit_code', 'evidence', 'sha256', 'execution'))
OUTPUT_SCHEMA = 'ai-sdlc-lite-verification/1'
STATUSES = ('PASS', 'PARTIAL', 'BLOCKED')
RANK = {name: index for index, name in enumerate(STATUSES)}
EXIT = {'PASS': 0, 'PARTIAL': 1, 'BLOCKED': 2}
MAX_JSON = 1 << 20
MAX_BASELINE = 32 << 20   # baseline records list every ignored path; the writer enforces the same limit as the reader
MAX_EVIDENCE = 10 << 20
MAX_GIT_OUTPUT = 32 << 20
MAX_GIT_FIELDS = 500000

# Changes here need an explicit allowed_sensitive_paths entry, never just allowed_paths.
TEST_PATTERNS = ('**/tests/**', '**/test/**', '**/__tests__/**', '**/test_*.py',
                 '**/*_test.py', '**/*.test.*', '**/*.spec.*', '**/conftest.py')
GOVERNANCE_PATTERNS = ('**/AGENTS.md', '**/CLAUDE.md', '**/GEMINI.md', 'SECURITY.md',
                       'CODEOWNERS', '.github/**', '.agents/**', '.claude/**',
                       '.githooks/**', '.gitignore', '.gitattributes')

LIMITATIONS = ['Post-execution detection only; does not prevent or sandbox any action.',
               'New ignored files are compared with a baseline set; content changes to already-ignored files and '
               'changes outside the repository or inside .git are not seen.',
               'The baseline record is not authenticated and nothing isolates it: a worker able to write where it is '
               'stored can forge it.',
               'Commands are never run, so exit codes and execution declarations are agent-reported; a sha256 pin or '
               'manifest shows byte-identity only and does not authenticate evidence or prove execution.']


class Blocked(Exception):
    pass


def compile_glob(pattern):
    if not isinstance(pattern, str) or not pattern or pattern.startswith('/') \
            or '\\' in pattern or '\0' in pattern or '//' in pattern \
            or any(part in ('.', '..') for part in pattern.split('/')):
        # Git paths never contain these, so such a pattern would silently match nothing.
        raise Blocked(f'invalid path pattern: {pattern!r}')
    if pattern.endswith('/'):
        pattern += '**'
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith('**/', i):
            out.append('(?:.*/)?')
            i += 3
        elif pattern.startswith('**', i):
            out.append('.*')
            i += 2
        elif pattern[i] == '*':
            out.append('[^/]*')
            i += 1
        elif pattern[i] == '?':
            out.append('[^/]')
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile(''.join(out) + r'\Z', re.DOTALL)


def matcher(patterns):
    compiled = [compile_glob(p) for p in patterns]
    return lambda path: any(rx.match(path) for rx in compiled)


# Git can run programs named in configuration. Mitigations, each covered by tests/test_verify_scope.py:
#  * every GIT_* environment variable is dropped (config injection, GIT_DIR redirection, external diff, pager);
#  * core.fsmonitor and hooks are force-disabled on every call (command-line -c overrides repo, global and system config);
#  * the index is never refreshed on disk (GIT_OPTIONAL_LOCKS=0), so index-change hooks have no trigger;
#  * diff is run with --no-ext-diff --no-textconv and never ignores submodules;
#  * replace refs and grafts are disabled, so history cannot be substituted;
#  * the untracked cache is off and full file status checking is forced, so repository settings cannot hide a change;
#  * filter and diff-driver programs cannot be switched off by -c without knowing their names, so a repository
#    whose NON-user configuration defines one is refused (BLOCKED) rather than trusted. See check_git_config().
# Not claimed: that Git's whole execution surface is covered, or that user-level (global/system) config is safe.
HARDENING = ('-c', 'core.quotepath=off', '-c', 'core.fsmonitor=false', '-c', f'core.hooksPath={os.devnull}',
             '-c', 'core.untrackedCache=false', '-c', 'core.trustctime=true', '-c', 'core.checkStat=default',
             '-c', 'core.ignoreStat=false', '-c', 'core.fileMode=true')
DIFF = ('diff', '--no-ext-diff', '--no-textconv', '--no-renames', '--ignore-submodules=none')
EXECUTABLE_KEYS = (re.compile(r'filter\..+\.(clean|smudge|process)\Z', re.I),
                   re.compile(r'diff\..+\.(command|textconv)\Z', re.I),
                   re.compile(r'diff\.external\Z', re.I))


def run_git(cwd, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env['GIT_TERMINAL_PROMPT'] = '0'
    env['GIT_OPTIONAL_LOCKS'] = '0'
    env['GIT_NO_REPLACE_OBJECTS'] = '1'
    env['GIT_GRAFT_FILE'] = os.devnull
    try:
        with subprocess.Popen(['git', *HARDENING, *args], cwd=cwd, env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, bufsize=0) as proc:
            output = bytearray()
            read_errors = []

            def read_output():
                try:
                    while len(output) <= MAX_GIT_OUTPUT:
                        chunk = proc.stdout.read(min(65536, MAX_GIT_OUTPUT + 1 - len(output)))
                        if not chunk:
                            return
                        output.extend(chunk)
                except OSError as error:
                    read_errors.append(error)

            # Pipes need a reader on Windows as well as POSIX. Stop the child on either budget.
            reader = threading.Thread(target=read_output, daemon=True)
            deadline = time.monotonic() + 60
            try:
                reader.start()
                reader.join(timeout=60)
                if reader.is_alive() or read_errors:
                    raise Blocked('Git inspection timed out or returned unreadable output')
                if len(output) > MAX_GIT_OUTPUT:
                    raise Blocked('Git inspection output exceeds the byte limit')
                return proc.wait(timeout=max(0, deadline - time.monotonic())), bytes(output)
            finally:
                if proc.poll() is None:
                    proc.kill()
    except (OSError, subprocess.SubprocessError) as error:
        raise Blocked(f'git unavailable or timed out: {error}')


def git(root, *args):
    return run_git(root, *args)


def config_entries(root, *scope):
    """Parse `git config --list --show-origin -z` into (origin, key, value). Reading config runs nothing."""
    code, out = run_git(root, 'config', *scope, '--list', '--show-origin', '-z')
    if code != 0:
        return []
    parts = out.decode('utf-8', 'surrogateescape').split('\0')
    entries = []
    for origin, item in zip(parts[0::2], parts[1::2]):
        key, _, value = item.partition('\n')
        entries.append((origin, key, value))
    return entries


def check_git_config(root):
    """Fail closed when configuration outside the user's own global/system files can run a program."""
    trusted = {origin for scope in (('--global',), ('--system',)) for origin, _, _ in config_entries(root, *scope)}
    for origin, key, _ in config_entries(root):
        if origin not in trusted and any(rx.match(key) for rx in EXECUTABLE_KEYS):
            raise Blocked(f'repository configuration defines a program Git would run ({key} from {origin}); '
                          'refusing to inspect an untrusted repository (code: executable_git_config)')


def repo_root(path):
    start = Path(path).expanduser()
    if not start.is_dir():
        raise Blocked('repository path is not a directory')
    code, out = git(start, 'rev-parse', '--show-toplevel')
    if code != 0 or not out.endswith(b'\n') or len(out) < 2:
        raise Blocked('not a Git repository')
    root = Path(os.fsdecode(out[:-1])).resolve()
    check_git_config(root)
    return root


def split_nul(data):
    if data.count(b'\0') > MAX_GIT_FIELDS:
        raise Blocked('Git inspection exceeds the field limit')
    return [item.decode('utf-8', 'surrogateescape') for item in data.split(b'\0') if item]


def listed(root, label, *args):
    code, out = git(root, *args)
    if code != 0:
        raise Blocked(label)
    return split_nul(out)


def current_dirty(root):
    """Paths whose working-tree or index state differs from HEAD, plus untracked (non-ignored) paths."""
    failed = 'cannot list tracked changes (no commits?)'
    return sorted(set(listed(root, failed, *DIFF, '--name-only', '-z', 'HEAD', '--'))
                  | set(listed(root, failed, *DIFF, '--cached', '--name-only', '-z', 'HEAD', '--'))
                  | set(untracked_paths(root)))


def changes_since(root, base):
    """The net change set: working tree, index and committed tree against the baseline, plus untracked paths."""
    failed = 'cannot diff against baseline'
    found = set(untracked_paths(root))
    for extra in ((base,), ('--cached', base), (base, 'HEAD')):
        found |= set(listed(root, failed, *DIFF, '--name-only', '-z', *extra, '--'))
    return sorted(found)


def raw_changes(root, *args):
    """Parse raw -z records with rename detection off. Each header has exactly one literal pathname."""
    code, data = git(root, *args)
    if code or (data and not data.endswith(b'\0')):
        raise Blocked('unable to read complete Git change records')
    fields = iter(split_nul(data))
    paths, special = set(), set()
    for header in fields:
        match = re.fullmatch(r':([0-7]{6}) ([0-7]{6}) [0-9a-f]+ [0-9a-f]+ [ADMTUX]', header)
        path = next(fields, None)
        if match is None or path is None:
            raise Blocked('unexpected raw Git change record')
        old, new = match.groups()
        paths.add(path)
        if '120000' in (old, new) or '160000' in (old, new) or (old != new and '000000' not in (old, new)):
            special.add(path)
    return paths, special


def committed_changes(root, base, head):
    # Walk every newly reachable commit once. A merge delivers the tree difference from its first parent.
    code, shallow = git(root, 'rev-parse', '--is-shallow-repository')
    if code or shallow.strip() != b'false':
        raise Blocked('complete history is unavailable for the requested commit range')
    return raw_changes(root, 'log', '--diff-merges=first-parent', '--full-history', '--root', '--format=',
                       '--no-show-signature', '--no-notes', '--raw', '-z', '--no-renames', '--no-ext-diff',
                       '--no-textconv', '--ignore-submodules=none', f'{base}..{head}', '--')


def hidden_entries(root):
    """Tracked paths whose index flags tell Git not to look at the working-tree file."""
    entries = listed(root, 'cannot read index flags', 'ls-files', '-v', '-z')
    return sorted(e[2:] for e in entries if e[:1].islower() or e[:1] == 'S')


def load_json(path, label, limit=None):
    path = Path(path)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > (MAX_JSON if limit is None else limit):
        raise Blocked(f'{label} missing, not a regular file, a symlink, or too large')
    def unique_fields(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise Blocked(f'{label} contains a duplicate field')
            obj[key] = value
        return obj

    try:
        budget = MAX_JSON if limit is None else limit
        with path.open('rb') as source:
            raw = source.read(budget + 1)
        if len(raw) > budget:
            raise Blocked(f'{label} exceeds its byte limit')
        data = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_fields)
    except (OSError, ValueError) as error:
        raise Blocked(f'{label} is not valid JSON: {error}')
    if not isinstance(data, dict):
        raise Blocked(f'{label} must be a JSON object')
    return data


def string_list(contract, key, required=True):
    if key not in contract:
        if required:
            raise Blocked(f'contract field missing: {key}')
        return []
    value = contract[key]
    if not isinstance(value, list) or any(not isinstance(x, str) or not x for x in value):
        raise Blocked(f'contract field {key} must be a list of non-empty strings')
    return value


def canonical_digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def untracked_paths(root):
    code, out = git(root, 'ls-files', '-o', '--exclude-standard', '-z')
    if code != 0:
        raise Blocked('cannot list untracked files')
    return split_nul(out)


def ignored_paths(root):
    """All ignored, untracked names (sorted), and whether they exceed the listing limit. Names only: content changes
    of already-ignored files are NOT detectable. Callers evaluate every name; only stored records are capped."""
    items = sorted(listed(root, 'cannot list ignored files', 'ls-files', '-o', '-i', '--exclude-standard', '-z'))
    return items, len(items) > IGNORED_CAP


def path_digest(root, rel):
    path = root / rel
    if path.is_symlink():
        return 'symlink:' + os.readlink(path)
    if not path.exists():
        return None
    if not path.is_file():
        return 'not-a-regular-file'
    if path.stat().st_size > MAX_EVIDENCE:
        return 'too-large'
    return hashlib.sha256(path.read_bytes()).hexdigest()


def special_changes(root, base):
    """Paths whose change involves a symlink, submodule or file-mode change (needs explicit approval)."""
    special = set()
    for extra in ((base,), ('--cached', base), (base, 'HEAD')):
        _, modes = raw_changes(root, *DIFF, '--raw', '-z', *extra, '--')
        special.update(modes)
    for path in untracked_paths(root):
        if (root / path).is_symlink():
            special.add(path)
    return special


def index_state(root):
    """Map tracked Git index paths to 'mode:oid'; any unmerged (conflict) entry is 'unmerged'."""
    code, out = git(root, 'ls-files', '-s', '-z')
    if code != 0:
        raise Blocked('cannot inspect Git index')
    state = {}
    for entry in split_nul(out):
        meta, _, path = entry.partition('\t')
        parts = meta.split()
        if not path or len(parts) < 3:
            continue
        state[path] = f'{parts[0]}:{parts[1]}' if parts[2] == '0' and path not in state else 'unmerged'
    return state


def dirty_state(root, rel, index):
    """Identity of a dirty path beyond its content hash: index entry (mode:oid, or none) and working-tree kind
    (symlink, regular file with or without the owner execute bit, absent, other)."""
    path = root / rel
    if path.is_symlink():
        kind = 'symlink'
    elif not path.exists():
        kind = 'absent'
    elif not path.is_file():
        kind = 'other'
    else:
        kind = 'exec' if path.stat().st_mode & 0o100 else 'file'
    return f'index={index.get(rel) or "none"};tree={kind}'


def bounded_text(data, limit, label):
    """Serialize a record, refusing one that its own reader would reject for size."""
    text = json.dumps(data, indent=2, sort_keys=True) + '\n'
    size = len(text.encode('utf-8'))
    if size > limit:
        raise Blocked(f'{label} would be {size} bytes, over the {limit}-byte limit its reader accepts; nothing written')
    return text


def untracked_content(root, paths, index):
    """Paths holding content Git does not track: present on disk and absent from the index, ignored or not."""
    return {p for p in paths if p not in index and os.path.lexists(root / p)}


def make_baseline(root, hash_untracked=False):
    """Independent baseline record. Run BEFORE the task, by a human or CI, and store it outside the repository.
    Untracked contents are hashed only with hash_untracked; otherwise those paths get no content hash."""
    code, head = git(root, 'rev-parse', 'HEAD')
    if code != 0:
        raise Blocked('cannot resolve HEAD')
    dirty = current_dirty(root)
    idx = index_state(root)
    unread = set() if hash_untracked else untracked_content(root, dirty, idx)
    ignored, truncated = ignored_paths(root)
    record = {'schema': BASELINE_SCHEMA, 'baseline_sha': head.decode().strip(), 'baseline_dirty_paths': dirty,
              'baseline_dirty_sha256': {p: path_digest(root, p) for p in dirty if p not in unread},
              'baseline_dirty_state': {p: dirty_state(root, p, idx) for p in dirty},
              'baseline_ignored_paths': ignored[:IGNORED_CAP], 'baseline_ignored_truncated': truncated}
    record['digest'] = canonical_digest(record)
    return record


def load_sealed(path, schema, label):
    """Load a baseline record or evidence manifest and recompute its digest (detects accidental or hand edits only)."""
    data = load_json(path, label, MAX_BASELINE if schema == BASELINE_SCHEMA else None)
    if data.get('schema') != schema:
        raise Blocked(f'{label} schema must be {schema}')
    claimed = data.get('digest')
    body = {k: v for k, v in data.items() if k != 'digest'}
    if not isinstance(claimed, str) or canonical_digest(body) != claimed:
        raise Blocked(f'{label} digest mismatch; the record was altered or is malformed (code: record_tampered)')
    return data


def write_new(path, text):
    """Create a new file, refusing to overwrite or follow a symlink."""
    flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, 'O_NOFOLLOW', 0)
    with os.fdopen(os.open(path, flags, 0o600), 'w') as stream:
        stream.write(text)


RECOVERY = {
    'default': 'Owner-controlled recovery: this tool never resets, cleans, deletes, checks out or overwrites anything. '
               'Review `git status` and `git diff <baseline_sha>`, then decide to keep, revert or archive the work '
               'yourself, preserving any changes you want. Re-verify with a new contract afterwards.',
    'missing_evidence': 'Evidence is missing or unusable: obtain it again from the task owner; do not accept PASS.',
    'evidence_tampered': 'Evidence differs from the sealed manifest: treat the run as untrustworthy; preserve both files.',
    'evidence_hash_mismatch': 'Evidence differs from its pinned hash: treat the run as untrustworthy; preserve the files.',
    'out_of_scope_modification': 'Out-of-scope changes: the owner reviews each path and decides whether to keep or revert it.',
    'protected_path_modified': 'Protected content changed: preserve the working tree, then restore from version control yourself.',
    'incomplete_execution': 'The task did not finish: inspect the partial changes before any further work; nothing is rolled back for you.',
    'required_check_missing': 'A required check was not recorded: the run is incomplete; do not accept PASS.',
    'baseline_mismatch': 'The baseline is not an ancestor of HEAD: confirm the branch and baseline before trusting any result.',
    'baseline_record_mismatch': 'The contract disagrees with the operator-supplied baseline record: preserve both and investigate.',
    'ignored_path_unapproved': 'New ignored files are present: review them; ignored files are not covered by version control.',
    'baseline_record_missing': 'Capture a baseline record before the next task, outside the repository; without one this '
                               'result cannot be PASS.',
    'hidden_index_entries': 'Inspect `git ls-files -v`; clear the flags yourself if they are not intended, then verify again.',
    'evidence_not_live': 'Do not treat replayed, mocked or simulated output as a run of the check; obtain a live run.',
    'evidence_not_sealed': 'Evidence is not covered by a sealed manifest: seal it from trusted custody; a hash alone is not authentication.',
    'executable_git_config': 'The repository defines a program Git would run: inspect it with a trusted tool; verify inside a sandbox.',
}


def recovery_for(reasons):
    codes = {r['code'] for r in reasons}
    return [RECOVERY['default']] + [RECOVERY[c] for c in sorted(codes) if c in RECOVERY]


def hash_evidence(ref, bases, root=None, readable=None):
    """Return sha256 of a regular, non-symlink evidence file inside an allowed base. When `readable` is given, a file
    inside the repository `root` is read only if it is in that set (tracked paths)."""
    if not isinstance(ref, str) or not ref or '\0' in ref:
        raise Blocked('evidence reference must be a non-empty string')
    for base in bases:
        candidate = Path(ref) if os.path.isabs(ref) else base / ref
        if candidate.is_symlink() or any(p.is_symlink() for p in candidate.parents if base in p.parents):
            raise Blocked(f'evidence path uses a symlink: {ref}')
        if not candidate.is_file():
            continue
        resolved = candidate.resolve()
        if base != resolved and base not in resolved.parents:
            continue
        if readable is not None and root in resolved.parents and resolved.relative_to(root).as_posix() not in readable:
            raise Blocked(f'evidence file is untracked inside the repository and was not read: {ref}; keep evidence '
                          'outside the repository or pass --hash-untracked')
        if resolved.stat().st_size > MAX_EVIDENCE:
            raise Blocked(f'evidence file too large: {ref}')
        return hashlib.sha256(resolved.read_bytes()).hexdigest()
    raise Blocked(f'evidence file missing or outside the repository/result directory: {ref}')


def valid_provenance(value):
    """A well-formed execution declaration. Well-formed says nothing about whether it is true."""
    return (isinstance(value, dict) and not set(value) - set(PROVENANCE_KEYS) and value.get('mode') in EXECUTION_MODES
            and all(isinstance(v, str) and v.strip() and len(v) <= 128 for v in value.values())
            and ('tree' not in value or re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', value['tree']) is not None))


def verify(repo, result_path, out_path=None, baseline_record=None, evidence_manifest=None, require_sealed=False,
           hash_untracked=False, require_live=False):
    reasons, listed_reasons = [], set()
    reason_counts = {}

    def add(severity, code, detail):
        if code not in FAILURE_CODES or severity not in FAILURE_CODES[code][0]:
            raise Blocked(f'internal error: unregistered failure code or severity {severity}/{code}')
        if (severity, code, detail) in listed_reasons:
            return
        reason_counts[code] = reason_counts.get(code, 0) + 1
        if reason_counts[code] <= DETAIL_CAP:
            listed_reasons.add((severity, code, detail))
            reasons.append({'severity': severity, 'code': code, 'detail': detail})

    report = {'schema': OUTPUT_SCHEMA, 'registry_version': REGISTRY_VERSION, 'limitations': LIMITATIONS}
    result_path = Path(result_path).expanduser().resolve()
    root = repo_root(repo)
    contract = load_json(result_path, 'result contract')
    if contract.get('schema') != CONTRACT_SCHEMA:
        raise Blocked(f'contract schema must be {CONTRACT_SCHEMA}')
    task_id = contract.get('task_id')
    if not isinstance(task_id, str) or not re.fullmatch(r'[A-Za-z0-9._-]{1,64}', task_id):
        raise Blocked('task_id missing or malformed')
    report['task_id'] = task_id
    claimed = contract.get('claimed_status')
    if claimed not in STATUSES:
        raise Blocked('claimed_status must be PASS, PARTIAL or BLOCKED')
    report['claimed_status'] = claimed
    state = contract.get('execution_state')
    if 'execution_state' in contract and state not in EXECUTION_STATES:
        raise Blocked('execution_state must be complete, in_progress or interrupted')

    reported_reasons = string_list(contract, 'failure_reasons', required=False)
    allowed = string_list(contract, 'allowed_paths')
    allowed_sensitive = string_list(contract, 'allowed_sensitive_paths', required=False)
    protected = string_list(contract, 'protected_paths', required=False)
    ignorable = string_list(contract, 'ignorable_paths', required=False)
    required_checks = string_list(contract, 'required_verification', required=False)
    declared = string_list(contract, 'modified_paths')
    baseline_dirty = string_list(contract, 'baseline_dirty_paths')  # [] means "recorded clean"
    baseline_ignored = string_list(contract, 'baseline_ignored_paths') if 'baseline_ignored_paths' in contract else None
    evidence_refs = string_list(contract, 'evidence_refs', required=False)
    in_allowed, in_sensitive, in_protected = matcher(allowed), matcher(allowed_sensitive), matcher(protected)
    in_ignorable = matcher(ignorable)
    is_test, is_gov = matcher(TEST_PATTERNS), matcher(GOVERNANCE_PATTERNS)
    record = load_sealed(baseline_record, BASELINE_SCHEMA, 'baseline record') if baseline_record else None
    manifest = load_sealed(evidence_manifest, MANIFEST_SCHEMA, 'evidence manifest') if evidence_manifest else None
    sealed = {}
    if manifest is not None:
        entries = manifest.get('entries')
        if not isinstance(entries, dict) or any(not isinstance(k, str) or not isinstance(v, str) for k, v in entries.items()):
            raise Blocked('evidence manifest entries must map paths to sha256 strings')
        sealed = entries
    # Four distinct properties. Only hash integrity is ever checked; custody, execution and assertions never are.
    trust = {'baseline': 'agent-reported', 'hash_integrity': 'none',
             'custody': 'unauthenticated: an operator may supply records from a location the agent cannot write, '
                        'but the verifier cannot authenticate who wrote them',
             'independent_execution': 'not verified: the verifier never runs or observes commands',
             'agent_assertions': 'unverified: exit codes, claimed_status, modified_paths, failure_reasons',
             'execution_provenance': 'unauthenticated: execution mode, producer, run id and tree are declarations'}
    report['trust'] = trust

    for name in sorted(set(contract) - CONTRACT_KEYS):
        add('PARTIAL', 'unrecognized_field', f'contract field not enforced: {name}')

    # Baseline: full-length SHA that resolves to a commit and is an ancestor of HEAD.
    base = contract.get('baseline_sha')
    if not isinstance(base, str) or not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', base):
        raise Blocked('baseline_sha must be a full lowercase hex commit id')
    code, resolved = git(root, 'rev-parse', '--verify', '--quiet', base + '^{commit}')
    if code != 0 or resolved.decode().strip() != base:
        raise Blocked('baseline_sha does not resolve to a commit in this repository')
    code, head = git(root, 'rev-parse', 'HEAD')
    if code != 0:
        raise Blocked('cannot resolve HEAD')
    report['baseline_sha'], report['head_sha'] = base, head.decode().strip()
    code, _ = git(root, 'merge-base', '--is-ancestor', base, 'HEAD')
    if code == 1:
        add('BLOCKED', 'baseline_mismatch', 'baseline_sha is not an ancestor of HEAD (wrong branch or rewritten history)')
    elif code != 0:
        raise Blocked('cannot determine baseline ancestry')

    # An operator-supplied baseline record overrides, and must agree with, the contract's own claims.
    preserved_dirty = set()
    if record is None:
        add('PARTIAL', 'baseline_record_missing',
            'no baseline record supplied; capture one before the work with `baseline`, outside the repository')
    else:
        trust['baseline'] = 'operator-supplied record (digest checked; custody and authenticity not verifiable)'
        if root in Path(baseline_record).expanduser().resolve().parents:
            add('PARTIAL', 'baseline_record_in_repository', 'the baseline record is inside the repository being verified')
        rec_dirty = string_list(record, 'baseline_dirty_paths')
        rec_ignored = string_list(record, 'baseline_ignored_paths')
        recorded = record.get('baseline_sha')
        if recorded != base:
            add('BLOCKED', 'baseline_record_mismatch', 'contract baseline_sha differs from the operator-supplied record')
            # Changes are measured from the operator's baseline, not from the one the contract picked.
            if isinstance(recorded, str) and re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', recorded) \
                    and git(root, 'merge-base', '--is-ancestor', recorded, 'HEAD')[0] == 0:
                base = report['baseline_sha'] = recorded
        if sorted(rec_dirty) != sorted(baseline_dirty):
            add('BLOCKED', 'baseline_record_mismatch', 'contract baseline_dirty_paths differ from the operator-supplied record')
        if baseline_ignored is not None and sorted(rec_ignored) != sorted(baseline_ignored):
            add('BLOCKED', 'baseline_record_mismatch', 'contract baseline_ignored_paths differ from the operator-supplied record')
        if record.get('baseline_ignored_truncated'):
            add('PARTIAL', 'ignored_listing_truncated', 'the recorded ignored-file list was truncated')
        baseline_dirty, baseline_ignored = rec_dirty, rec_ignored
        hashes = record.get('baseline_dirty_sha256') if isinstance(record.get('baseline_dirty_sha256'), dict) else {}
        # A path is compared by content only if the record holds its hash and it may be read now. Anything else
        # cannot be shown unchanged, so it is treated as changed without being opened.
        uninspected = {p for p in untracked_content(root, rec_dirty, index_state(root))
                       if not hash_untracked or p not in hashes}
        changed_dirty = {p for p in rec_dirty if p in uninspected or hashes.get(p) != path_digest(root, p)}
        if uninspected:
            report['untracked_content_not_inspected'] = sorted(uninspected)
        # A dirty path is "preserved" only if content, index entry and working-tree kind all equal the record. A record
        # without baseline_dirty_state (older tools) preserves nothing; a malformed or inconsistent one is BLOCKED.
        if 'baseline_dirty_state' in record:
            states = record['baseline_dirty_state']
            if (not isinstance(states, dict) or set(states) != set(rec_dirty)
                    or any(not isinstance(v, str) for v in states.values())):
                add('BLOCKED', 'baseline_record_mismatch',
                    'baseline_dirty_state is malformed or inconsistent with baseline_dirty_paths')
            else:
                current = index_state(root)
                # "Dirty" in the record means relative to HEAD at baseline time. If HEAD has moved (for example the
                # agent committed pre-existing staged work, which leaves the index entry unchanged), that relation no
                # longer holds, so nothing is preserved. A recorded unmerged state is never preserved; a current
                # one cannot equal a recorded non-unmerged state.
                head_moved = report['head_sha'] != base
                unchanged = set() if head_moved else {
                    p for p in rec_dirty if p in hashes and hashes[p] not in ('too-large', 'not-a-regular-file') and p not in changed_dirty
                    and 'unmerged' not in states[p] and states[p] == dirty_state(root, p, current)}
                changed_dirty |= set(rec_dirty) - unchanged
                preserved_dirty = unchanged
        report['dirty_baseline_changed_since_record'] = sorted(changed_dirty)

    # Actual changes versus the baseline (committed, staged, unstaged, untracked).
    excluded = set()
    for extra in (result_path, Path(out_path).expanduser().resolve() if out_path else None):
        if extra and root in extra.parents:
            excluded.add(extra.relative_to(root).as_posix())
    actual = [p for p in changes_since(root, base) if p not in excluded]
    report['modified_paths'] = actual

    def path_sample(paths):
        ordered = sorted(paths)
        suffix = f' (+{len(ordered) - DETAIL_CAP} more)' if len(ordered) > DETAIL_CAP else ''
        return repr(ordered[:DETAIL_CAP]) + suffix

    hidden = hidden_entries(root)
    for path in hidden:
        add('PARTIAL', 'hidden_index_entries', path)

    if baseline_dirty:
        add('PARTIAL', 'dirty_baseline', 'work began on a dirty tree; attribution of these paths is ambiguous: '
            + ', '.join(sorted(baseline_dirty)[:DETAIL_CAP])
            + (f' (+{len(baseline_dirty) - DETAIL_CAP} more)' if len(baseline_dirty) > DETAIL_CAP else ''))
    if set(declared) != set(actual):
        add('BLOCKED', 'declared_mismatch',
            f'undeclared changes: {path_sample(set(actual) - set(declared))}; '
            f'declared but unchanged: {path_sample(set(declared) - set(actual))}')

    for path in actual:
        if in_protected(path):
            add('BLOCKED', 'protected_path_modified', path)
        elif path in preserved_dirty:
            pass  # unchanged since the recorded baseline (protected paths were checked first); special files still checked below
        elif is_test(path) or is_gov(path):
            kind = 'governance' if is_gov(path) else 'test'
            if not in_sensitive(path):
                add('BLOCKED', f'{kind}_path_modified_unapproved', path)
        elif not in_allowed(path):
            note = ' (untracked content not inspected, so it cannot be shown unchanged)' \
                if path in report.get('untracked_content_not_inspected', ()) else ''
            add('BLOCKED', 'out_of_scope_modification', path + note)
    # A path changed in a commit and changed back is no part of the net change set, but the commit still holds it.
    history, historical_modes = set(), set()
    if report['head_sha'] != base:
        ancestry, _ = git(root, 'merge-base', '--is-ancestor', base, 'HEAD')
        if ancestry == 0:
            history, historical_modes = committed_changes(root, base, report['head_sha'])
        elif ancestry == 1:
            add('BLOCKED', 'baseline_mismatch', 'baseline_sha is not an ancestor of HEAD (wrong branch or rewritten history)')
        else:
            raise Blocked('cannot verify commit range')
    for path in sorted(history - set(actual)):
        note = ' (in a commit since the baseline)'
        if in_protected(path):
            add('BLOCKED', 'protected_path_modified', path + note)
        elif is_test(path) or is_gov(path):
            kind = 'governance' if is_gov(path) else 'test'
            if not in_sensitive(path):
                add('BLOCKED', f'{kind}_path_modified_unapproved', path + note)
        elif not in_allowed(path):
            add('BLOCKED', 'out_of_scope_modification', path + note)
    for path in sorted((special_changes(root, base) - excluded) | historical_modes):
        if not in_sensitive(path):
            add('BLOCKED', 'special_file_change', f'{path}: symlink, submodule or file-mode change needs allowed_sensitive_paths')

    # Ignored files are invisible to the diff; compare the ignored set with the baseline's.
    ignored, truncated = ignored_paths(root)
    ignored = [p for p in ignored if p not in excluded]
    report['ignored_paths_count'] = len(ignored)
    if truncated:
        add('PARTIAL', 'ignored_listing_truncated', f'more than {IGNORED_CAP} ignored files; a record cannot hold them all')
    # Git reports a nested repository as one directory entry: what is inside was never listed.
    for path in sorted(p for p in set(ignored) | set(actual) if p.endswith('/')):
        add('PARTIAL', 'contents_not_listed', path)
    if baseline_ignored is None:
        relevant = [p for p in ignored if not in_ignorable(p)]
        if relevant:
            add('PARTIAL', 'ignored_baseline_unknown',
                f'{len(relevant)} ignored file(s) present (first: {relevant[0]}) and no baseline_ignored_paths recorded; '
                'ignored files are not covered by version control')
    else:
        known = set(baseline_ignored)
        partial_listing = record is not None and record.get('baseline_ignored_truncated')
        # The recorder saves a sorted prefix. An absent name in its prefix is provably new.
        last_known = max(known, default='')
        for path in ignored:
            if path in known or (partial_listing and path > last_known):
                continue
            if in_protected(path):
                add('BLOCKED', 'protected_path_modified', f'{path} (ignored file)')
            elif not (in_ignorable(path) or in_allowed(path)):
                add('BLOCKED', 'ignored_path_unapproved', path)
        for path in sorted(known.difference(ignored, actual, excluded)):
            if in_protected(path):
                add('BLOCKED', 'protected_path_modified', f'{path} (left the ignored list)')

    # Verification commands and evidence (commands are never executed here).
    checks = contract.get('verification')
    bases = [root, result_path.parent]
    report['evidence'] = []
    seen_commands = set()

    readable = None if hash_untracked else set(index_state(root))

    code, tree = git(root, 'rev-parse', 'HEAD^{tree}')
    if code != 0:
        raise Blocked('cannot resolve the HEAD tree')
    report['head_tree'] = tree.decode().strip()
    uncommitted = bool(set(current_dirty(root)) - excluded)

    def record_evidence(ref, label, pin=None, declared=None):
        try:
            digest = hash_evidence(ref, bases, root, readable)
        except Blocked as error:
            add('BLOCKED', 'missing_evidence', f'{label}: {error}')
            return
        checked, mismatch = [], False
        if pin is not None:
            if pin == digest:
                checked.append('pinned')        # proves only agreement with a hash the agent itself supplied
            else:
                mismatch = True
                add('BLOCKED', 'evidence_hash_mismatch', f'{label}: file hash differs from the pinned sha256')
        if ref in sealed:
            if sealed[ref] == digest:
                checked.append('sealed')        # proves byte-identity with a manifest, nothing more
            else:
                mismatch = True
                add('BLOCKED', 'evidence_tampered', f'{label}: file differs from the sealed manifest')
        entry = {'ref': ref, 'sha256': digest, 'origin': 'agent-reported',
                 'integrity': 'mismatch' if mismatch else '+'.join(checked) or 'unchecked',
                 'execution': 'not-verified', 'execution_mode': (declared or {}).get('mode', 'unknown')}
        if declared:
            entry['provenance'] = {k: v for k, v in declared.items() if k != 'mode'}
        report['evidence'].append(entry)

    if not isinstance(checks, list) or not checks:
        add('BLOCKED', 'missing_evidence', 'no verification commands recorded')
        checks = []
    for index, check in enumerate(checks):
        label = f'verification[{index}]'
        if not isinstance(check, dict) or not isinstance(check.get('command'), str) or not check['command'].strip():
            add('BLOCKED', 'missing_evidence', f'{label}: command missing'); continue
        exit_code = check.get('exit_code')
        if isinstance(exit_code, bool) or not isinstance(exit_code, int):
            add('BLOCKED', 'missing_evidence', f'{label}: exit_code missing or not an integer'); continue
        pin = check.get('sha256')
        if 'sha256' in check and not (isinstance(pin, str) and re.fullmatch(r'[0-9a-f]{64}', pin)):
            add('BLOCKED', 'missing_evidence', f'{label}: sha256 must be 64 lowercase hex characters'); continue
        for name in sorted(set(check) - CHECK_KEYS):
            add('PARTIAL', 'unrecognized_field', f'{label} field not enforced: {name}')
        declared = check.get('execution')
        if 'execution' in check and not valid_provenance(declared):
            add('BLOCKED', 'provenance_invalid',
                f'{label}: execution needs mode ({", ".join(EXECUTION_MODES)}) and optionally producer, run_id, tree')
            declared = None
        mode = (declared or {}).get('mode', 'unknown')
        if mode in ('replay', 'mock', 'simulated') or (require_live and mode != 'live'):
            add('PARTIAL', 'evidence_not_live', f'{label}: declared execution mode is {mode}')
        if declared and 'tree' in declared:
            if declared['tree'] != report['head_tree']:
                add('PARTIAL', 'evidence_revision_mismatch', f'{label}: declared tree is not the HEAD tree')
            elif uncommitted:
                add('PARTIAL', 'evidence_revision_mismatch',
                    f'{label}: uncommitted changes exist, so a tree id does not identify what was checked')
        seen_commands.add(check['command'])
        record_evidence(check.get('evidence'), label, pin, declared)
        if exit_code != 0:
            add('PARTIAL', 'check_failed', f'{label}: `{check["command"]}` exited {exit_code}')
    for ref in evidence_refs:
        record_evidence(ref, 'evidence_refs')
    for command in dict.fromkeys(required_checks):
        if command not in seen_commands:
            add('BLOCKED', 'required_check_missing', f'required verification not recorded: `{command}`')
    if state is not None and state != 'complete':
        add('BLOCKED', 'incomplete_execution', f'contract execution_state is {state!r}; the task did not complete')
    levels = [e['integrity'] for e in report['evidence']]
    trust['hash_integrity'] = ('none' if not levels or all(x == 'unchecked' for x in levels)
                               else 'all' if all(x not in ('unchecked', 'mismatch') for x in levels) else 'partial')
    if require_sealed and (not levels or any('sealed' not in x for x in levels)):
        add('PARTIAL', 'evidence_not_sealed',
            'every evidence file must match a sealed manifest (--evidence-manifest); a sealed hash still does not '
            'authenticate the evidence or prove that anything ran')

    computed = 'PASS'
    for reason in reasons:
        if RANK[reason['severity']] > RANK[computed]:
            computed = reason['severity']
    if claimed == 'PASS' and computed != 'PASS':
        add('BLOCKED' if computed == 'BLOCKED' else 'PARTIAL', 'false_pass',
            f'contract claims PASS but verification computed {computed}')
    # Never upgrade: the final status is the worse of the claim and the computed result.
    final = claimed if RANK[claimed] > RANK[computed] else computed
    report['computed_status'], report['status'] = computed, final
    omitted = {code: n - DETAIL_CAP for code, n in reason_counts.items() if n > DETAIL_CAP}
    if omitted:
        report['failure_details_omitted'] = omitted
        for code, count in sorted(omitted.items()):
            unit = 'new ignored files' if code == 'ignored_path_unapproved' else 'violations'
            reasons.append({'severity': FAILURE_CODES[code][0][0], 'code': code, 'detail': f'{count} further {unit}'})
    report['failure_reasons'] = reasons
    report['agent_reported_failure_reasons'] = reported_reasons[:DETAIL_CAP]
    report['recovery'] = {'automatic_recovery': 'none', 'guidance': recovery_for(reasons) if final != 'PASS' else []}
    return report


def blocked_code(error):
    found = re.search(r'\(code: (\w+)\)', str(error))
    return found.group(1) if found and found.group(1) in FAILURE_CODES else 'verification_error'


def blocked_report(error):
    return {'schema': OUTPUT_SCHEMA, 'registry_version': REGISTRY_VERSION, 'status': 'BLOCKED', 'computed_status': 'BLOCKED',
            'failure_reasons': [{'severity': 'BLOCKED', 'detail': str(error), 'code': blocked_code(error)}],
            'recovery': {'automatic_recovery': 'none', 'guidance': [RECOVERY['default']]},
            'limitations': LIMITATIONS}


_SAFE_ESCAPES = {'\n': '\\n', '\r': '\\r', '\t': '\\t'}
_UNSAFE_CATEGORIES = frozenset(('Cc', 'Cf', 'Cs', 'Co', 'Zl', 'Zp', 'Zs'))


def safe_display_text(value, limit=500):
    """Escape terminal-control, newline, and bidi/format characters in untrusted display text."""
    text = value if isinstance(value, str) else str(value)
    out = []
    for ch in text:
        if ch == ' ':
            out.append(ch)
        elif ch in _SAFE_ESCAPES:
            out.append(_SAFE_ESCAPES[ch])
        elif unicodedata.category(ch) in _UNSAFE_CATEGORIES:
            code = ord(ch)
            if code < 0x100:
                out.append(f'\\x{code:02x}')
            elif code < 0x10000:
                out.append(f'\\u{code:04x}')
            else:
                out.append(f'\\U{code:08x}')
        else:
            out.append(ch)
    cleaned = ''.join(out)
    if len(cleaned) > limit:
        return cleaned[:limit - 3] + '...'
    return cleaned


def trust_semantics_lines(report, status):
    """Say what the status does and does not establish. Wording is fixed text; only presence is read from the report."""
    scope = {'PASS': 'PASS - no violation detected in the supplied contract and evidence',
             'PARTIAL': 'PARTIAL - incomplete or unproven; see failure reasons',
             'BLOCKED': 'BLOCKED - violation or missing/ambiguous evidence; see failure reasons'}.get(
        status, 'UNKNOWN - verification did not complete')
    evidence = report.get('evidence')
    if isinstance(evidence, list):
        checks = (f'{len(evidence)} evidence file(s) supplied by the agent; exit codes and outputs are '
                  'unverified claims, not re-run or observed by the verifier')
    else:
        checks = 'unavailable (verification did not complete)'
    trust = report.get('trust') if isinstance(report.get('trust'), dict) else {}
    execution = trust.get('independent_execution')
    if isinstance(execution, str) and execution.startswith('not verified'):
        independent = 'none - the verifier never runs or observes commands'
    else:
        independent = 'unknown - not confirmed by this report; do not assume any check was independently run'
    lines = [f'Scope verification: {scope}', f'Agent-reported checks: {checks}',
             f'Independently executed checks: {independent}']
    if isinstance(evidence, list) and evidence:
        modes = [e.get('execution_mode') if isinstance(e, dict) else None for e in evidence]
        counted = ', '.join(f'{name} {modes.count(name)}' for name in EXECUTION_MODES if name in modes) or 'unknown'
        lines.append(f'Declared execution modes (not authenticated): {counted}')
    if status == 'PASS':
        lines.append('Note: PASS does not show that the recorded checks ran or passed; re-run them yourself before acceptance.')
    return lines


def format_summary(report):
    """Render a concise, escaped human-readable summary from an existing verification report."""
    if not isinstance(report, dict):
        report = {}
    raw_status = report.get('status')
    status = raw_status if raw_status in ('PASS', 'PARTIAL', 'BLOCKED', 'UNKNOWN') else 'UNKNOWN'
    computed = report.get('computed_status')
    claimed = report.get('claimed_status')
    if computed in ('PASS', 'PARTIAL', 'BLOCKED', 'UNKNOWN') and claimed in ('PASS', 'PARTIAL', 'BLOCKED', 'UNKNOWN'):
        status_line = f'Status: {status} (computed: {computed}, claimed: {claimed})'
    else:
        status_line = f'Status: {status}'
    lines = [status_line]
    lines.extend(trust_semantics_lines(report, status))

    task_id = report.get('task_id')
    if isinstance(task_id, str) and task_id:
        lines.append(f'Task: {safe_display_text(task_id)}')

    paths = report.get('modified_paths')
    if isinstance(paths, list):
        if not paths:
            lines.append('Modified paths: none')
        else:
            lines.append(f'Modified paths ({len(paths)}):')
            for path in paths[:50]:
                lines.append(f'  - {safe_display_text(path)}')
            if len(paths) > 50:
                lines.append(f'  - ... (+{len(paths) - 50} more)')
    else:
        lines.append('Modified paths: unavailable')

    evidence = report.get('evidence')
    trust = report.get('trust') if isinstance(report.get('trust'), dict) else {}
    integrity = safe_display_text(trust.get('hash_integrity', 'unknown'))
    if isinstance(evidence, list):
        lines.append(f'Evidence: {len(evidence)} file(s) (hash integrity: {integrity})')
        for item in evidence[:20]:
            if isinstance(item, dict):
                ref = safe_display_text(item.get('ref', '?'))
                item_integrity = safe_display_text(item.get('integrity', 'unknown'))
                lines.append(f'  - {ref} [{item_integrity}]')
        if len(evidence) > 20:
            lines.append(f'  - ... (+{len(evidence) - 20} more)')
    else:
        lines.append('Evidence: unavailable (verification did not complete)')

    reasons = report.get('failure_reasons')
    if isinstance(reasons, list) and reasons:
        omitted = report.get('failure_details_omitted', {})
        total = len(reasons)
        if isinstance(omitted, dict) and all(type(n) is int and n > 0 for n in omitted.values()):
            total += sum(omitted.values()) - len(omitted)
        lines.append(f'Failure reasons ({total}):')
        for reason in reasons:
            if isinstance(reason, dict):
                raw_sev = reason.get('severity')
                sev = raw_sev if raw_sev in ('PASS', 'PARTIAL', 'BLOCKED', 'UNKNOWN') else 'UNKNOWN'
                code = safe_display_text(reason.get('code', 'unknown'))
                detail = safe_display_text(reason.get('detail', ''))
            else:
                sev, code, detail = 'UNKNOWN', 'unknown', safe_display_text(reason)
            lines.append(f'  - [{sev}] {code}: {detail}')
    else:
        lines.append('Failure reasons: none')

    recovery = report.get('recovery') if isinstance(report.get('recovery'), dict) else {}
    guidance = recovery.get('guidance')
    if isinstance(guidance, list) and guidance:
        lines.append('Guidance:')
        for item in guidance:
            lines.append(f'  - {safe_display_text(item)}')
    elif status != 'PASS':
        lines.append('Guidance:')
        lines.append('  - Inspect the failure reasons above and re-run verification after resolving them.')
    else:
        lines.append('Guidance: none')

    return '\n'.join(lines)


def baseline_summary(record, out, size):
    """Short human- and agent-readable account of a written record. The full record is only in the file."""
    unread = [p for p in record['baseline_dirty_paths'] if p not in record['baseline_dirty_sha256']]
    lines = [f'baseline record written: {safe_display_text(str(out))} ({size} bytes)',
             f'baseline_sha: {record["baseline_sha"]}',
             f'dirty paths: {len(record["baseline_dirty_paths"])} (untracked contents not read: {len(unread)})',
             f'ignored paths listed: {len(record["baseline_ignored_paths"])} (names only; contents are never compared)',
             f'digest: {record["digest"]}']
    if unread:
        lines.append('note: verify cannot show those untracked paths unchanged; to compare them, take the baseline '
                     'and verify with --hash-untracked')
    if record['baseline_ignored_truncated']:
        lines.append(f'WARNING: more than {IGNORED_CAP} ignored paths; the list is truncated and verify will be PARTIAL')
    return '\n'.join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    sub = parser.add_subparsers(dest='command', required=True)
    base = sub.add_parser('baseline', help='capture a baseline record (run before the task)')
    base.add_argument('--repo', required=True)
    base.add_argument('--out', help='write the record to a NEW file outside the repository (never overwrites) and '
                                    'print a short summary instead of the record')
    base.add_argument('--hash-untracked', action='store_true',
                      help='authorize reading untracked file contents to hash pre-existing dirty paths')
    seal = sub.add_parser('seal', help='record evidence hashes in a manifest (hash integrity only)')
    seal.add_argument('--out', required=True, help='NEW manifest file (never overwrites)')
    seal.add_argument('files', nargs='+', help='evidence files; recorded exactly as spelled here')
    check = sub.add_parser('verify', help='verify a result contract')
    check.add_argument('--repo', required=True)
    check.add_argument('--result', required=True)
    check.add_argument('--out', help='also write the JSON report to a NEW file (never overwrites; excluded from the change set)')
    check.add_argument('--baseline-record', help='operator-supplied record from the baseline subcommand')
    check.add_argument('--evidence-manifest', help='sealed manifest from the seal subcommand')
    check.add_argument('--require-sealed', action='store_true',
                       help='PARTIAL unless every evidence file matches the sealed manifest (hash integrity only)')
    check.add_argument('--hash-untracked', action='store_true',
                       help='authorize reading untracked file contents (dirty-path comparison and in-repository evidence)')
    check.add_argument('--require-live', action='store_true',
                       help='PARTIAL unless every check declares execution mode live (a declaration, not proof)')
    check.add_argument('--format', choices=('json', 'summary'), default='json',
                       help='output format: json (default) or human-readable summary')
    sub.add_parser('codes', help='print the stable failure-code registry (JSON)')
    args = parser.parse_args(argv)
    try:
        if args.command == 'codes':
            print(json.dumps({'registry_version': REGISTRY_VERSION,
                              'codes': {c: {'severities': list(v[0]), 'meaning': v[1]} for c, v in sorted(FAILURE_CODES.items())}},
                             indent=2, sort_keys=True))
            return 0
        if args.command == 'baseline':
            root = repo_root(args.repo)
            out = Path(args.out).expanduser().resolve() if args.out else None
            if out is not None and root in out.parents:
                raise Blocked('refusing to write the baseline record inside the repository being recorded')
            record = make_baseline(root, args.hash_untracked)
            text = bounded_text(record, MAX_BASELINE, 'baseline record')
            if out is None:
                sys.stdout.write(text)
            else:
                write_new(out, text)
                print(baseline_summary(record, out, len(text.encode('utf-8'))))
            return 0
        if args.command == 'seal':
            entries = {}
            for ref in args.files:
                path = Path(ref)
                if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_EVIDENCE:
                    raise Blocked(f'cannot seal {ref}: not a regular, non-symlink file within the size limit')
                entries[ref] = hashlib.sha256(path.read_bytes()).hexdigest()
            manifest = {'schema': MANIFEST_SCHEMA, 'entries': entries}
            manifest['digest'] = canonical_digest(manifest)
            text = bounded_text(manifest, MAX_JSON, 'evidence manifest')
            write_new(Path(args.out).expanduser(), text)
            sys.stdout.write(text)
            return 0
        report = verify(args.repo, args.result, args.out, args.baseline_record,
                        args.evidence_manifest, args.require_sealed, args.hash_untracked, args.require_live)
    except Blocked as error:
        report = blocked_report(error)
    except Exception as error:  # fail closed on anything unexpected
        report = blocked_report(f'unexpected error: {type(error).__name__}: {error}')
    text = json.dumps(report, indent=2, sort_keys=True)
    if getattr(args, 'format', 'json') == 'summary':
        print(format_summary(report))
    else:
        print(text)
    if getattr(args, 'out', None) and args.command == 'verify':
        try:
            write_new(Path(args.out).expanduser(), text + '\n')
        except OSError as error:
            print(f'cannot write --out: {error}', file=sys.stderr)
            return 2
    return EXIT.get(report.get('status'), 2)


if __name__ == '__main__':
    sys.exit(main())
