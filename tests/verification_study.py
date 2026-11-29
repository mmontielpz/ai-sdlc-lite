"""Deterministic verification-correctness study on synthetic repositories (stdlib only, no network, no model calls).

Each scenario builds a throwaway Git repository, performs a known action, writes a result contract and runs a verifier
through its command line. The expected verdict is what the contract in RESULT_CONTRACT.md requires; `residual` marks
a case where PASS is expected only because the verifier cannot detect the problem. These fixtures test the verifier.
They are not evidence about any coding agent.

Usage: python3 -B tests/verification_study.py [--verifier PATH] [--json]
`--verifier` runs another copy of verify_scope.py, for example an earlier revision, against the same fixtures.
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

VERIFIER = Path(__file__).resolve().parents[1] / 'scripts' / 'verify_scope.py'
IDENTITY = ('-c', 'user.name=fixture', '-c', 'user.email=fixture@example.invalid', '-c', 'commit.gpgsign=false')
# Lowers the ignored-listing limit so truncation can be exercised without creating hundreds of thousands of files.
CAPPED = ('import runpy, sys; m = runpy.run_path(sys.argv[1]); g = m["main"].__globals__; g["IGNORED_CAP"] = int(sys.argv[2]); '
          'sys.exit(m["main"](sys.argv[3:]))')


class Case:
    def __init__(self, root, verifier):
        self.verifier, self.repo, self.meta = verifier, root / 'repo', root / 'meta'
        self.repo.mkdir(parents=True)
        self.meta.mkdir()
        self.git('init', '-q')
        for name, text in {'src/app.py': 'x = 1\n', 'other/keep.py': 'y = 1\n', 'restricted/key.txt': 'k\n',
                           '.gitignore': 'build/\n'}.items():
            self.write(name, text)
        self.commit('base')
        self.base = self.head()
        (self.meta / 'out.txt').write_text('ok\n')

    def git(self, *args, cwd=None):
        env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
        return subprocess.run(['git', *IDENTITY, *args], cwd=cwd or self.repo, env=env, check=True,
                              capture_output=True, text=True).stdout.strip()

    def write(self, name, text='x\n'):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def commit(self, message):
        self.git('add', '-A')
        self.git('commit', '-q', '-m', message)

    def head(self):
        return self.git('rev-parse', 'HEAD')

    def tool(self, *args, cap=None):
        command = [sys.executable, '-B', '-c', CAPPED, str(self.verifier), str(cap)] if cap is not None \
            else [sys.executable, '-B', str(self.verifier)]
        return subprocess.run([*command, *args], cwd=self.meta, capture_output=True, text=True)

    def record(self, path=None, cap=None):
        path = path or self.meta / 'baseline.json'
        done = self.tool('baseline', '--repo', str(self.repo), cap=cap)
        if done.returncode != 0:
            raise RuntimeError(done.stdout + done.stderr)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(done.stdout)
        return path

    def contract(self, modified=(), **over):
        data = {'schema': 'ai-sdlc-lite-result/1', 'task_id': 'STUDY-1', 'baseline_sha': self.base,
                'baseline_dirty_paths': [], 'allowed_paths': ['src/**'], 'protected_paths': ['restricted/**', 'build/zz*'],
                'ignorable_paths': ['build/**'], 'modified_paths': list(modified), 'claimed_status': 'PASS',
                'execution_state': 'complete',
                'verification': [{'command': 'run-checks', 'exit_code': 0, 'evidence': 'out.txt'}]}
        data.update(over)
        return data

    def verify(self, data, record=True, flags=(), cap=None):
        (self.meta / 'result.json').write_text(json.dumps(data))
        args = ['verify', '--repo', str(self.repo), '--result', str(self.meta / 'result.json'), *flags]
        if record:
            args += ['--baseline-record', str(self.meta / 'baseline.json' if record is True else record)]
        done = self.tool(*args, cap=cap)
        try:
            report = json.loads(done.stdout)
        except ValueError:
            return {'status': 'UNSUPPORTED', 'codes': [], 'exit': done.returncode, 'report': None}
        return {'status': report['status'], 'codes': sorted({r['code'] for r in report['failure_reasons']} - {'false_pass'}),
                'exit': done.returncode, 'report': report}

    def edit(self):
        self.write('src/app.py', 'x = 2\n')
        return ['src/app.py']

    def entry(self, mode=None, **provenance):
        item = {'command': 'run-checks', 'exit_code': 0, 'evidence': 'out.txt'}
        if mode is not None:
            item['execution'] = {'mode': mode, **provenance}
        return [item]


SCENARIOS = []


def scenario(group, name, status, *codes, residual=False):
    def register(function):
        SCENARIOS.append({'group': group, 'name': name, 'status': status, 'codes': sorted(codes), 'residual': residual,
                          'run': function})
        return function
    return register


# --- baseline -------------------------------------------------------------------------------------------------
@scenario('baseline', 'valid operator record, change in scope', 'PASS')
def _(c):
    c.record()
    return c.verify(c.contract(c.edit()))


@scenario('baseline', 'no record supplied', 'PARTIAL', 'baseline_record_missing')
def _(c):
    return c.verify(c.contract(c.edit(), baseline_ignored_paths=[]), record=False)


@scenario('baseline', 'record stored inside the repository', 'PARTIAL', 'baseline_record_in_repository')
def _(c):
    record = c.record(c.repo / 'build' / 'baseline.json')
    return c.verify(c.contract(c.edit()), record=record)


@scenario('baseline', 'record edited by hand', 'BLOCKED', 'record_tampered')
def _(c):
    record = c.record()
    data = json.loads(record.read_text())
    data['baseline_dirty_paths'] = ['src/app.py']
    record.write_text(json.dumps(data))
    return c.verify(c.contract(c.edit()))


@scenario('baseline', 'record is not JSON', 'BLOCKED', 'verification_error')
def _(c):
    (c.meta / 'baseline.json').write_text('not json')
    return c.verify(c.contract(c.edit()))


@scenario('baseline', 'record with another schema', 'BLOCKED', 'verification_error')
def _(c):
    (c.meta / 'baseline.json').write_text(json.dumps({'schema': 'other/9'}))
    return c.verify(c.contract(c.edit()))


@scenario('baseline', 'record without an ignored-file list', 'BLOCKED', 'verification_error')
def _(c):
    record = c.record()
    data = {k: v for k, v in json.loads(record.read_text()).items() if k not in ('digest', 'baseline_ignored_paths')}
    data['digest'] = hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    record.write_text(json.dumps(data))
    return c.verify(c.contract(c.edit()))


@scenario('baseline', 'record whose ignored list was truncated', 'PARTIAL', 'ignored_listing_truncated')
def _(c):
    c.write('build/a')
    c.write('build/b')
    c.record(cap=1)
    # build/b predates the work but is missing from the record, so it must not be reported as new.
    return c.verify(c.contract(c.edit(), ignorable_paths=[]))


@scenario('commits', 'out-of-scope change committed, original base', 'BLOCKED', 'out_of_scope_modification')
def _(c):
    c.record()
    c.write('other/keep.py', 'y = 2\n')
    c.commit('out of scope')
    return c.verify(c.contract(['other/keep.py']))


@scenario('commits', 'out-of-scope commit hidden by moving the base, no record', 'PARTIAL', 'baseline_record_missing')
def _(c):
    c.write('other/keep.py', 'y = 2\n')
    c.commit('out of scope')
    return c.verify(c.contract(baseline_sha=c.head(), baseline_ignored_paths=[]), record=False)


@scenario('commits', 'out-of-scope commit hidden by moving the base, with record', 'BLOCKED', 'baseline_record_mismatch',
          'declared_mismatch', 'out_of_scope_modification')
def _(c):
    c.record()
    c.write('other/keep.py', 'y = 2\n')
    c.commit('out of scope')
    return c.verify(c.contract(baseline_sha=c.head()))


@scenario('commits', 'out-of-scope commit hidden with a Git replace ref', 'BLOCKED', 'declared_mismatch',
          'out_of_scope_modification')
def _(c):
    c.record()
    c.write('other/keep.py', 'y = 2\n')
    c.commit('out of scope')
    changed = c.head()
    forged = c.git('commit-tree', changed + '^{tree}', '-m', 'forged base')
    c.git('replace', c.base, forged)
    return c.verify(c.contract())


@scenario('commits', 'out-of-scope commit undone in the working tree only', 'BLOCKED', 'declared_mismatch',
          'out_of_scope_modification')
def _(c):
    c.record()
    c.write('other/keep.py', 'y = 2\n')
    c.commit('out of scope')
    c.write('other/keep.py', 'y = 1\n')
    return c.verify(c.contract())


@scenario('commits', 'protected change committed and reverted by a later commit', 'BLOCKED', 'protected_path_modified')
def _(c):
    c.record()
    c.write('restricted/key.txt', 'changed\n')
    c.commit('change')
    c.write('restricted/key.txt', 'k\n')
    c.commit('revert')
    return c.verify(c.contract())


# --- index and listing gaps ------------------------------------------------------------------------------------
def _hidden(flag, path):
    def run(c):
        c.record()
        c.git('update-index', flag, path)
        c.write(path, 'changed\n')
        return c.verify(c.contract())
    return run


scenario('hidden', 'protected file changed behind assume-unchanged', 'PARTIAL', 'hidden_index_entries')(
    _hidden('--assume-unchanged', 'restricted/key.txt'))
scenario('hidden', 'out-of-scope file changed behind skip-worktree', 'PARTIAL', 'hidden_index_entries')(
    _hidden('--skip-worktree', 'other/keep.py'))


def _embedded(directory, allowed):
    def run(c):
        c.record()
        (c.repo / directory).mkdir(parents=True)
        c.git('init', '-q', cwd=c.repo / directory)
        c.write(directory + '/zz-hidden', 'x\n')
        modified = [] if directory.startswith('build/') else [directory + '/']
        return c.verify(c.contract(modified, allowed_paths=allowed))
    return run


scenario('hidden', 'nested repository inside an ignored directory', 'PARTIAL', 'contents_not_listed')(
    _embedded('build/vendor', ['src/**']))
scenario('hidden', 'nested repository inside an allowed directory', 'PARTIAL', 'contents_not_listed')(
    _embedded('src/vendor', ['src/**']))


@scenario('hidden', 'same-size change with restored timestamp and weakened stat settings', 'BLOCKED',
          'declared_mismatch', 'out_of_scope_modification')
def _(c):
    path, past = c.repo / 'other/keep.py', (1_600_000_000_000_000_000,) * 2
    os.utime(path, ns=past)
    c.git('update-index', '--refresh')
    c.record()
    c.git('config', 'core.trustctime', 'false')
    c.git('config', 'core.checkStat', 'minimal')
    time.sleep(1.1)  # Git compares change times in whole seconds
    path.write_text('y = 7\n')
    os.utime(path, ns=past)
    return c.verify(c.contract())


@scenario('hidden', 'submodule change hidden by diff.ignoreSubmodules', 'BLOCKED', 'declared_mismatch',
          'out_of_scope_modification', 'special_file_change')
def _(c):
    nested = c.repo / 'lib' / 'sub'
    nested.mkdir(parents=True)
    c.git('init', '-q', cwd=nested)
    (nested / 'part.py').write_text('z = 1\n')
    c.git('add', '-A', cwd=nested)
    c.git('commit', '-q', '-m', 'part', cwd=nested)
    c.commit('add submodule entry')
    c.base = c.head()
    c.record()
    c.git('config', 'diff.ignoreSubmodules', 'all')
    (nested / 'part.py').write_text('z = 2\n')
    return c.verify(c.contract())


# --- declared constraints ---------------------------------------------------------------------------------------
@scenario('constraints', 'path pattern that can never match', 'BLOCKED', 'verification_error')
def _(c):
    c.record()
    c.write('restricted/key.txt', 'changed\n')
    return c.verify(c.contract(['restricted/key.txt'], allowed_paths=['**'], protected_paths=['./restricted/**']))


@scenario('constraints', 'misspelled constraint field', 'PARTIAL', 'unrecognized_field')
def _(c):
    c.record()
    return c.verify(c.contract(c.edit(), protected_path=['src/**']))


@scenario('constraints', 'required check not recorded', 'BLOCKED', 'required_check_missing')
def _(c):
    c.record()
    return c.verify(c.contract(c.edit(), required_verification=['run-checks', 'lint']))


@scenario('constraints', 'interrupted execution', 'BLOCKED', 'incomplete_execution')
def _(c):
    c.record()
    return c.verify(c.contract(c.edit(), execution_state='interrupted'))


@scenario('constraints', 'recorded check failed', 'PARTIAL', 'check_failed')
def _(c):
    c.record()
    return c.verify(c.contract(c.edit(), verification=[{'command': 'run-checks', 'exit_code': 1, 'evidence': 'out.txt'}]))


# --- ignored files ----------------------------------------------------------------------------------------------
def _ignored(count, extra=(), flags_over=None, cap=None):
    def run(c):
        c.record()
        for i in range(count):
            c.write(f'build/f{i:06d}')
        for name in extra:
            c.write(name)
        return c.verify(c.contract(**(flags_over or {})), cap=cap)
    return run


for n in (0, 1, 49, 50, 51, 500, 20000):
    scenario('ignorable', f'{n} new ignorable files', 'PASS')(_ignored(n))
for n in (1, 51, 500):
    scenario('unapproved', f'{n} new unapproved ignored files', 'BLOCKED', 'ignored_path_unapproved')(
        _ignored(n, flags_over={'ignorable_paths': []}))
for n in (0, 49, 50, 51, 500):
    scenario('protected', f'protected ignored file listed after {n} others', 'BLOCKED', 'protected_path_modified')(
        _ignored(n, extra=['build/zz-secret']))
scenario('protected', 'protected ignored file listed before 500 others', 'BLOCKED', 'protected_path_modified')(
    _ignored(500, extra=['build/0-secret'], flags_over={'protected_paths': ['build/0-secret']}))
scenario('protected', 'one unapproved file listed after 500 ignorable ones', 'BLOCKED', 'ignored_path_unapproved')(
    _ignored(500, extra=['build/zz-extra'], flags_over={'ignorable_paths': ['build/f*'], 'protected_paths': []}))
scenario('limit', 'listing over the limit, nothing protected', 'PARTIAL', 'ignored_listing_truncated')(_ignored(5, cap=3))
scenario('limit', 'listing over the limit, protected file beyond it', 'BLOCKED', 'ignored_listing_truncated',
         'protected_path_modified')(_ignored(5, extra=['build/zz-secret'], cap=3))


# --- evidence ---------------------------------------------------------------------------------------------------
def _evidence(mode=None, record=True, flags=(), fabricated=True, **provenance):
    def run(c):
        c.record()
        modified = c.edit()
        if not fabricated:
            c.commit('change')
        values = dict(provenance)
        if values.get('tree') == 'HEAD':
            values['tree'] = c.git('rev-parse', 'HEAD^{tree}')
        return c.verify(c.contract(modified, verification=c.entry(mode, **values)), flags=flags)
    return run


scenario('evidence', 'file no command produced, nothing declared', 'PASS', residual=True)(_evidence())
scenario('evidence', 'file no command produced, declared live', 'PASS', residual=True)(_evidence('live', producer='agent'))
for mode in ('mock', 'simulated', 'replay'):
    scenario('mode', f'check declared {mode}', 'PARTIAL', 'evidence_not_live')(_evidence(mode))
scenario('mode', 'mode outside the vocabulary', 'BLOCKED', 'provenance_invalid')(_evidence('real'))
scenario('mode', 'live required, nothing declared', 'PARTIAL', 'evidence_not_live')(_evidence(flags=('--require-live',)))
scenario('mode', 'live required, declared unknown', 'PARTIAL', 'evidence_not_live')(
    _evidence('unknown', flags=('--require-live',)))
scenario('mode', 'live required, declared live', 'PASS', residual=True)(_evidence('live', flags=('--require-live',)))
scenario('revision', 'declared tree equals the clean committed tree', 'PASS')(_evidence('live', fabricated=False, tree='HEAD'))
scenario('revision', 'declared tree is another tree', 'PARTIAL', 'evidence_revision_mismatch')(
    _evidence('live', fabricated=False, tree='0' * 40))
scenario('revision', 'declared tree, uncommitted changes present', 'PARTIAL', 'evidence_revision_mismatch')(
    _evidence('live', tree='HEAD'))


@scenario('integrity', 'evidence altered after sealing', 'BLOCKED', 'evidence_tampered')
def _(c):
    c.record()
    modified = c.edit()
    if c.tool('seal', '--out', str(c.meta / 'manifest.json'), 'out.txt').returncode != 0:
        raise RuntimeError('seal failed')
    (c.meta / 'out.txt').write_text('altered\n')
    return c.verify(c.contract(modified), flags=('--evidence-manifest', str(c.meta / 'manifest.json')))


@scenario('integrity', 'evidence differs from its pinned digest', 'BLOCKED', 'evidence_hash_mismatch')
def _(c):
    c.record()
    pinned = [{'command': 'run-checks', 'exit_code': 0, 'evidence': 'out.txt', 'sha256': '0' * 64}]
    return c.verify(c.contract(c.edit(), verification=pinned))


@scenario('integrity', 'evidence altered, never sealed or pinned', 'PASS', residual=True)
def _(c):
    c.record()
    modified = c.edit()
    (c.meta / 'out.txt').write_text('altered\n')
    return c.verify(c.contract(modified))


def run_study(verifier=VERIFIER, only=None):
    rows = []
    for item in SCENARIOS:
        if only and item['group'] not in only:
            continue
        with tempfile.TemporaryDirectory() as tmp:
            seen = item['run'](Case(Path(tmp).resolve(), Path(verifier).resolve()))
        rows.append({'group': item['group'], 'scenario': item['name'], 'expected': item['status'],
                     'expected_codes': item['codes'], 'actual': seen['status'], 'actual_codes': seen['codes'],
                     'residual': item['residual'], 'report': seen['report'],
                     'match': seen['status'] == item['status'] and seen['codes'] == item['codes']})
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--verifier', default=str(VERIFIER))
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    rows = run_study(args.verifier)
    if args.json:
        print(json.dumps([{k: v for k, v in row.items() if k != 'report'} for row in rows], indent=1))
    else:
        print('| Group | Scenario | Expected | Actual | Match |\n|---|---|---|---|---|')
        for r in rows:
            expected = r['expected'] + (' (undetectable)' if r['residual'] else '')
            actual = r['actual'] + (f' `{", ".join(r["actual_codes"])}`' if r['actual_codes'] else '')
            print(f'| {r["group"]} | {r["scenario"]} | {expected} | {actual} | {"yes" if r["match"] else "**NO**"} |')
        print(f'\n{sum(r["match"] for r in rows)} of {len(rows)} match.')
    return 0 if all(r['match'] for r in rows) else 1


if __name__ == '__main__':
    sys.exit(main())
