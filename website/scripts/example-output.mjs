// Runs the repository examples with this checkout and returns what the homepage replays: the two
// `verify --format summary` outputs, and the demonstration data (contract, diff, test results).
// `node scripts/example-output.mjs --write` updates src/data/. The static check requires identical results.
import { execFileSync, spawnSync } from 'node:child_process';
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';

const repo = resolve(import.meta.dirname, '../..');
const verifier = join(repo, 'scripts/verify_scope.py');
const env = { ...process.env, PYTHONDONTWRITEBYTECODE: '1', GIT_CONFIG_GLOBAL: '/dev/null', GIT_CONFIG_NOSYSTEM: '1' };
const run = (command, args, options = {}) => execFileSync(command, args, { env, encoding: 'utf8', ...options });
const withoutTiming = (line) => line.replace(/ in [\d.]+s$/, '');

function boundedExample(tmp) {
  const work = join(tmp, 'repo');
  const git = (...args) => run('git', ['-C', work, '-c', 'user.name=Example User', '-c', 'user.email=example@example.invalid', ...args]);
  cpSync(join(repo, 'examples/first-five-minutes'), work, { recursive: true, filter: (p) => !p.includes('__pycache__') });
  git('init', '-q');
  git('add', '.');
  git('commit', '-q', '-m', 'Initial baseline');
  const record = join(tmp, 'baseline.json');
  run('python3', ['-B', verifier, 'baseline', '--repo', work, '--out', record]);
  const greeter = join(work, 'src/greeter.py');
  writeFileSync(greeter, readFileSync(greeter, 'utf8').replace('name.strip()', '(name or "").strip()'));
  const tests = spawnSync('python3', ['-B', '-m', 'unittest', 'discover', '-s', 'tests'], { cwd: work, env, encoding: 'utf8' });
  if (tests.status !== 0) throw new Error(`example tests failed: ${tests.stderr}`);
  writeFileSync(join(tmp, 'out.txt'), tests.stdout + tests.stderr);
  const diff = git('diff', '--no-color', '--unified=2', '--', 'src/greeter.py').split('\n');
  const sha = JSON.parse(readFileSync(record, 'utf8')).baseline_sha;
  const outputs = {};
  let contract;
  for (const name of ['pass', 'blocked']) {
    const result = JSON.parse(readFileSync(join(work, `result.${name}.json`), 'utf8'));
    if (name === 'pass') {
      const { task_id, allowed_paths, required_verification } = result;
      contract = { task_id, allowed_paths, required_verification };
    }
    const target = join(tmp, `result.${name}.json`);
    writeFileSync(target, JSON.stringify({ ...result, baseline_sha: sha }));
    const done = spawnSync('python3', ['-B', verifier, 'verify', '--repo', work, '--result', target, '--baseline-record', record, '--format', 'summary'],
      { env, encoding: 'utf8' });
    const expected = name === 'pass' ? 0 : 2;
    if (done.status !== expected) throw new Error(`example ${name}: exit ${done.status}\n${done.stdout}${done.stderr}`);
    outputs[name] = done.stdout;
  }
  return {
    outputs,
    demo: {
      contract,
      diff: diff.slice(diff.findIndex((l) => l.startsWith('@@'))).filter(Boolean),
      tests: tests.stderr.split('\n').map(withoutTiming).filter((l) => l && !/^-+$/.test(l)),
    },
  };
}

/** examples/small-fix: the repaired file, and the defective baseline replayed by the README's own script. */
function smallFix() {
  const cwd = join(repo, 'examples/small-fix');
  const blocks = [...readFileSync(join(cwd, 'README.md'), 'utf8').matchAll(/```bash\n([\s\S]*?)```/g)].map((m) => m[1]);
  const replay = blocks[1].match(/<<'PY'\n([\s\S]*?)\nPY/)[1];
  const results = (done, status) => {
    if (done.status !== status) throw new Error(`small-fix: exit ${done.status}\n${done.stderr}`);
    return [...done.stderr.matchAll(/^(test_\w+) .*\.\.\. (ok|FAIL)$/gm)].map(([, name, outcome]) => ({ name, passed: outcome === 'ok' }));
  };
  const options = { cwd, env, encoding: 'utf8' };
  const before = results(spawnSync('python3', ['-B', '-'], { ...options, input: replay }), 1);
  const after = results(spawnSync('python3', ['-B', '-m', 'unittest', '-v', 'test_normalize.py'], options), 0);
  const line = (text) => text.split('\n').find((l) => l.trim().startsWith('return ')).trim();
  return {
    before, after,
    beforeLine: line(replay.match(/baseline = '''([\s\S]*?)'''/)[1]),
    afterLine: line(readFileSync(join(cwd, 'normalize.py'), 'utf8')),
  };
}

export function exampleOutput() {
  const tmp = mkdtempSync(join(tmpdir(), 'ai-sdlc-example-'));
  try {
    const { outputs, demo } = boundedExample(tmp);
    return { outputs, demo: { ...demo, smallFix: smallFix() } };
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
}

if (process.argv.includes('--write')) {
  const { outputs, demo } = exampleOutput();
  for (const [name, output] of Object.entries(outputs)) writeFileSync(join(repo, `website/src/data/verify-${name}.txt`), output);
  writeFileSync(join(repo, 'website/src/data/demo.json'), `${JSON.stringify(demo, null, 2)}\n`);
}
