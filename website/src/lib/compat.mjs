// Compatibility, version and release facts, read from repository files at build time. A reader throws when the
// expected record is missing or changes shape, so a status cannot be shown after its source stops saying it.
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import distribution from '../data/distribution.json' with { type: 'json' };
import { read, version } from './canonical.mjs';

const fail = (what) => { throw new Error(`compatibility record not found: ${what}`); };
const adapter = (id) => JSON.parse(read(`adapters/agents/${id}/provider-adapter.json`));

/** The Claude Code smoke row of the README's qualification table. */
export function claudeSmoke() {
  const found = read('README.md').match(/^\| \*\*Claude Code \(`([\d.]+)`, (\w+)\)\*\* \| \*\*Experimental Smoke PASS\*\* \(operator-orchestrated\)/m)
    ?? fail('README Claude Code smoke row');
  if (!/Independent human clean-room \(`G3`\/`G10`\) \*\*PENDING\*\*; deep \*\*NOT RUN\*\*/.test(read('README.md'))) fail('README pending and deep status');
  const date = read('QUALIFICATION_MATRIX.md').match(new RegExp(`\\*\\*(\\d{4}-\\d\\d-\\d\\d)\\.\\*\\*[\\s\\S]*?Claude Code ${found[1].replaceAll('.', '\\.')} \\(\`([\\w.-]+)\`\\) ${found[2]} smoke`))
    ?? fail('qualification matrix smoke note');
  return { version: found[1], platform: found[2], date: date[1], model: date[2] };
}

/** Version string an adapter declaration records as observed. None of them claims compatibility or qualification. */
function observed(id) {
  const record = adapter(id);
  if (record.provider_version.compatibility_claim !== 'none' || record.qualification.deep !== 'NOT_RUN') fail(`${id} declaration changed`);
  return record.provider_version.observed;
}

/** One entry per agent. `level` is the strongest evidence the repository holds. */
export function agents() {
  const smoke = claudeSmoke();
  return [
    { name: 'Claude Code', tone: 'verify', level: 'Smoke tested', version: smoke.version,
      documented: 'Installation target (.claude/skills/).',
      observed: `Skill discovery with synthetic Skills on ${observed('claude-code')}.`,
      tested: `Experimental smoke run on ${smoke.platform} with ${smoke.version}, model ${smoke.model}, ${smoke.date}. Operator-orchestrated.`,
      qualified: 'No. Independent-person run pending; deep run not done.' },
    { name: 'OpenAI Codex', tone: 'plan', level: 'Observed once', version: observed('codex'),
      documented: 'Preview of the .agents/skills/ target; a read-only configuration declaration.',
      observed: `CLI ${observed('codex')} version and help inspected. An explicit Skill invocation was observed once in earlier work.`,
      tested: 'Partial historical slices only. No smoke run under the current plan.',
      qualified: 'No.' },
    { name: 'GitHub Copilot CLI', tone: 'plan', level: 'Observed once', version: observed('copilot'),
      documented: 'Preview of the .agents/skills/ target.',
      observed: `Project Skill added and listed on ${observed('copilot')}.`,
      tested: 'No recorded smoke run.',
      qualified: 'No.' },
    { name: 'Google Antigravity', tone: 'none', level: 'Not tested', documented: 'No.', observed: 'No.', tested: 'No.', qualified: 'No.' },
    { name: 'Gemini CLI', tone: 'none', level: 'Not tested', documented: 'No.', observed: 'No.', tested: 'No.', qualified: 'No.' },
  ];
}

/** Fragment under which the compatibility page shows an agent. */
export const anchor = (name) => name.toLowerCase().replaceAll(' ', '-');

/** Python versions in the CI test matrix. */
export const ciPython = () => read('.github/workflows/ci.yml').match(/^ +python: \['([\d.]+)', '([\d.]+)'\]/m)?.slice(1, 3) ?? fail('CI Python matrix');

export const websiteVersion = () => JSON.parse(readFileSync('package.json', 'utf8')).version;

/** The commit this build was made from: set by GitHub Actions, otherwise asked of Git. */
export function revision() {
  const given = process.env.GITHUB_SHA;
  if (given) return given;
  try {
    return execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
  } catch {
    return 'unrecorded';
  }
}

export { distribution, version };
