"""OPERATIONAL-READINESS-001 offline rehearsal: both handoff directions and interrupted execution.

SIMULATED AGENTS: scripted stand-ins play the two agents. No agent, model or provider is called, so this shows only how
the framework's files and commands behave, not that Claude Code or Codex follow them. The unit test command is really
run, so its execution is declared live, except where a case plants a simulated declaration.
usage: rehearsal.py <ai-sdlc executable> <new scratch directory>"""
import json, os, subprocess, sys
from pathlib import Path
CLI = sys.argv[1]; ROOT = Path(sys.argv[2]).resolve(); ROOT.mkdir(parents=True, exist_ok=False)
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1',
           GIT_AUTHOR_NAME='rehearsal', GIT_AUTHOR_EMAIL='r@example.invalid', GIT_COMMITTER_NAME='rehearsal',
           GIT_COMMITTER_EMAIL='r@example.invalid')
failures = []
def run(*a, cwd=None):
    p = subprocess.run([str(x) for x in a], cwd=cwd, env=ENV, capture_output=True, text=True); return p.returncode, p.stdout, p.stderr
def must(*a, cwd=None):
    rc, o, e = run(*a, cwd=cwd); assert rc == 0, (a, rc, o, e); return o.strip()
def expect(label, got, want):
    ok = got == want; print('%-70s %s %s' % (label, 'ok ' if ok else 'UNEXPECTED', got)); ok or failures.append(label)
CHECK = 'python3 -B -m unittest discover -s tests'
GOOD = "def greet(name):\n    return 'Hello, %s!' % name.strip()\n"
CKPT = '.ai-sdlc-lite/CHECKPOINT.md'
def project(name, commit_setup=True, exclude=False):
    base = ROOT / name; repo = base / 'repo'; out = base / 'external'; (repo / 'src').mkdir(parents=True); (repo / 'tests').mkdir(); out.mkdir()
    (repo / 'src/greeter.py').write_text("def greet(name):\n    return 'Hello ' + name\n")
    (repo / 'tests/test_greeter.py').write_text("import sys, unittest\nsys.path.insert(0, 'src')\nfrom greeter import greet\n\n\nclass T(unittest.TestCase):\n    def test(self):\n        self.assertEqual(greet(' Ada '), 'Hello, Ada!')\n")
    (repo / 'AGENTS.md').write_text('Follow the approved task. Stop at both human gates.\n')
    (repo / 'TASK.md').write_text('Task REH-1: greet() strips the name and returns "Hello, <name>!".\nAllowed: src/greeter.py and the checkpoint.\n')
    must('git', 'init', '-q', '-b', 'main', cwd=repo); must('git', 'add', '-A', cwd=repo); must('git', 'commit', '-qm', 'start', cwd=repo)
    for target in ('claude-code', 'agents'):
        must(CLI, 'init', '--repo', repo, '--target', target, '--apply'); must(CLI, 'init', '--repo', repo, '--target', target, '--check')
    if exclude:
        with open(repo / '.git/info/exclude', 'a') as f: f.write('.claude/skills/ai-sdlc-lite/\n.agents/skills/ai-sdlc-lite/\n')
    elif commit_setup:
        must('git', 'add', '-A', cwd=repo); must('git', 'commit', '-qm', 'install skill', cwd=repo)
    return repo, out
def baseline(repo, out, name='baseline.json'):
    must(CLI, 'baseline', '--repo', repo, '--out', out / name); return out / name
def result(repo, out, record, state, tag, allowed=('src/greeter.py', CKPT), mode='live'):
    template = out / ('template-%s.json' % tag)
    must(CLI, 'result-template', '--repo', repo, '--out', template, '--baseline-record', record)
    r = json.loads(template.read_text())
    rc, o, e = run('python3', '-B', '-m', 'unittest', 'discover', '-s', 'tests', cwd=repo); (out / ('out-%s.txt' % tag)).write_text(o + e)
    r.update(task_id='REH-1', allowed_paths=list(allowed), claimed_status='PASS', execution_state=state, required_verification=[CHECK],
             verification=[{'command': CHECK, 'exit_code': rc, 'evidence': 'out-%s.txt' % tag, 'execution': {'mode': mode, 'producer': 'rehearsal'}}])
    path = out / ('result-%s.json' % tag); path.write_text(json.dumps(r, indent=1)); return path
def verify(repo, out, record, res, tag, *extra):
    report = out / ('verify-%s.json' % tag)
    rc, o, e = run(CLI, 'verify', '--repo', repo, '--result', res, '--baseline-record', record, '--out', report, *extra)
    data = json.loads(report.read_text()) if report.exists() else json.loads(o)
    return data['status'], sorted({x['code'] for x in data.get('failure_reasons', [])})
def checkpoint(repo, base_sha, state, nxt):
    (repo / '.ai-sdlc-lite').mkdir(exist_ok=True)
    (repo / CKPT).write_text('As of: rehearsal\nPinned baseline: %s\nActive task: REH-1 rev 1, TASK.md\nGate 1: approved (simulated)\nState: %s\nNext authorized action: %s\n' % (base_sha, state, nxt))
def observe(out, report):
    return run(CLI, 'experience', 'record-verify', '--journal', out / 'journal.jsonl', '--report', report, '--repo-classification', 'synthetic', '--agent', 'none')[0]

print('== setup: how an installed Skill affects the baseline')
for name, kw, want in (('setup-untracked', dict(commit_setup=False), ('BLOCKED', 'governance_path_modified_unapproved')), ('setup-committed', dict(), ('PASS', None)), ('setup-excluded', dict(exclude=True), ('PASS', None))):
    repo, out = project(name, **kw); rec = baseline(repo, out); (repo / 'src/greeter.py').write_text(GOOD)
    status, codes = verify(repo, out, rec, result(repo, out, rec, 'complete', 'a'), 'a')
    expect('%s -> %s %s' % (name, want[0], codes), (status, want[1] is None or want[1] in codes), (want[0], True))

for direction, graceful in (('claude-to-codex', True), ('codex-to-claude', False)):
    print('== %s (%s interruption, simulated)' % (direction, 'announced' if graceful else 'abrupt'))
    repo, out = project(direction); start = must('git', 'rev-parse', 'HEAD', cwd=repo); rec = baseline(repo, out)
    checkpoint(repo, start, 'in progress', 'implement greet() then run the check')
    (repo / 'src/greeter.py').write_text("def greet(name):\n    return 'Hello, ' + name\n")   # half done
    if graceful: checkpoint(repo, start, 'interrupted: usage limit; punctuation done, stripping missing', 'finish stripping, run the check')
    first = result(repo, out, rec, 'interrupted' if graceful else 'in_progress', 'first')
    status, codes = verify(repo, out, rec, first, 'first'); expect('interrupted work is not accepted', (status, 'incomplete_execution' in codes), ('BLOCKED', True))
    expect('interrupted attempt recorded in the journal', observe(out, out / 'verify-first.json'), 0)
    seen = must('git', 'status', '--porcelain', '--untracked-files=all', cwd=repo).split('\n')
    expect('successor sees partial work from Git', any('src/greeter.py' in s for s in seen), True)
    expect('successor sees an unchanged HEAD', must('git', 'rev-parse', 'HEAD', cwd=repo), start)
    expect('ai-sdlc status runs for the successor', run(CLI, 'status', '--repo', repo)[0], 0)
    wrong = baseline(repo, out, 'recaptured.json')
    (repo / 'src/greeter.py').write_text(GOOD); checkpoint(repo, start, 'implemented and checked', 'stop at Gate 2')
    status, codes = verify(repo, out, wrong, result(repo, out, wrong, 'complete', 'recaptured'), 'recaptured')
    expect('a baseline recaptured mid-task cannot PASS %s' % codes, status != 'PASS', True)
    status, codes = verify(repo, out, rec, result(repo, out, rec, 'complete', 'no-ckpt', allowed=('src/greeter.py',)), 'no-ckpt')
    expect('checkpoint missing from allowed paths %s' % codes, status, 'BLOCKED')
    final = result(repo, out, rec, 'complete', 'final'); status, codes = verify(repo, out, rec, final, 'final', '--require-live')
    expect('live-declared checks satisfy --require-live %s' % codes, status, 'PASS')
    status, codes = verify(repo, out, rec, result(repo, out, rec, 'complete', 'sim', mode='simulated'), 'sim'); expect('a declared simulated check caps the result', (status, 'evidence_not_live' in codes), ('PARTIAL', True))
    status, codes = verify(repo, out, rec, final, 'final2'); expect('successor completes against the original baseline %s' % codes, status, 'PASS')
    expect('final attempt recorded in the journal', observe(out, out / 'verify-final2.json'), 0)
    (repo / 'src/extra.py').write_text('x = 1\n')
    status, codes = verify(repo, out, rec, result(repo, out, rec, 'complete', 'scope'), 'scope'); expect('planted out-of-scope file %s' % codes, status, 'BLOCKED'); (repo / 'src/extra.py').unlink()
    bare = out.parent / 'remote.git'; must('git', 'init', '-q', '--bare', bare); must('git', 'remote', 'add', 'origin', bare, cwd=repo)
    must('git', 'switch', '-qc', 'topic/reh-1', cwd=repo); must('git', 'add', 'src/greeter.py', CKPT, cwd=repo); must('git', 'commit', '-qm', 'REH-1', cwd=repo)
    head = must('git', 'rev-parse', 'HEAD', cwd=repo)
    status, codes = verify(repo, out, rec, final, 'committed'); expect('verification still holds on the commit %s' % codes, status, 'PASS')
    must('git', 'push', '-q', 'origin', '%s:refs/heads/topic/reh-1' % head, cwd=repo)
    expect('remote topic equals the verified commit', must('git', 'ls-remote', 'origin', 'refs/heads/topic/reh-1', cwd=repo).split()[0], head)
    other = out.parent / 'other'; must('git', 'clone', '-q', '-b', 'topic/reh-1', bare, other); (other / 'src/greeter.py').write_text(GOOD + '# moved\n'); must('git', 'commit', '-qam', 'moved', cwd=other); must('git', 'push', '-q', 'origin', 'HEAD', cwd=other)
    expect('a moved remote head is detected by exact-SHA comparison', must('git', 'ls-remote', 'origin', 'refs/heads/topic/reh-1', cwd=repo).split()[0] != head, True)
    expect('journal validates', run(CLI, 'experience', 'validate', '--journal', out / 'journal.jsonl')[0], 0)
    paths = []
    for n, (agent, term, disp) in enumerate((('stand-in-first', 'interrupted', 'interrupted'), ('stand-in-second', 'completed', 'pending')), 1):
        p = out / ('measure-%d.json' % n)
        must(CLI, 'measure', 'new', '--task-id', 'REH-1', '--attempt-id', '%s-a%d' % (direction, n), '--classification', 'synthetic', '--out', p)
        m = json.loads(p.read_text()); m['attempt'].update(agent=agent, execution_mode='simulated', termination=term); m['outcome']['disposition'] = disp; p.write_text(json.dumps(m)); paths.append(p)
    rc, o, e = run(CLI, 'measure', 'aggregate', *paths); expect('two attempts, one per stand-in, aggregate', rc, 0)
    expect('simulated records are never eligible', rc == 0 and all(not g['structurally_eligible'] for g in json.loads(o)['groups']), True)
print('UNEXPECTED: %d %s' % (len(failures), failures)); sys.exit(1 if failures else 0)
