"""Change-impact decisions for required CI. Standard library only; reads Git, writes GITHUB_OUTPUT.

  python -B tests/impact.py py39      py39=run|omit
  python -B tests/impact.py website   relevant=true|false, browser_candidate=true|false

An unknown base selects everything. browser_candidate only allows the website job to *compare* builds;
the browser checks are omitted solely when base and head produce identical output (.github/workflows/ci.yml).
"""
import os
import re
import subprocess
import sys

# The website job repeats this expression inside its container; tests/test_impact.py holds the two equal.
WEBSITE = (r'^(website/|\.agents/skills/kuwaken/references/|docs/(QUICKSTART|PUBLIC_ROADMAP)\.md$|docs/research/'
           r'|examples/|adapters/|scripts/verify_scope\.py$|tests/impact\.py$'
           r'|(README|WORKFLOW|VISION|ARCHITECTURE|RESULT_CONTRACT|SECURITY|QUALIFICATION|QUALIFICATION_MATRIX'
           r'|CONTRIBUTING)\.md$|LICENSE$|pyproject\.toml$|\.github/workflows/(ci|pages)\.yml$)')
# Changes that always run the browser checks: their sources, tests, toolchain, workflows and this classifier.
GUARDED = r'^(website/|\.github/|tests/impact\.py$)'

MANIFESTS = {'pyproject.toml', 'setup.py', 'setup.cfg', 'Pipfile', 'poetry.lock', 'package.json',
             'package-lock.json', 'requirements.txt', 'requirements-dev.txt'}
GOVERNANCE = {'AGENTS.md', 'CLAUDE.md', 'WORKFLOW.md', 'RESULT_CONTRACT.md', 'SECURITY.md', 'QUALIFICATION.md',
              'QUALIFICATION_MATRIX.md', 'CONTRIBUTING.md', 'ARCHITECTURE.md', 'VISION.md', 'SKILL.md'}
SENSITIVE = ('.github/', '.agents/', 'scripts/', 'tests/', 'docs/release/', 'docs/product/')


def changed(base):
    """Changed paths from base to HEAD, or None when the base is unknown. A failing diff raises."""
    if not base or base == '0' * 40:
        return None
    done = subprocess.run(['git', 'diff', '--name-only', '--no-renames', base, 'HEAD'],
                          check=True, text=True, capture_output=True)
    return [line for line in done.stdout.splitlines() if line]


def sensitive(path):
    name = path.rsplit('/', 1)[-1]
    return (path.endswith(('.py', '.sh', '.bash')) or name in MANIFESTS or name.startswith('requirements')
            or name in GOVERNANCE or path.startswith(SENSITIVE))


def py39(env):
    """Python 3.9 is omitted only for a known, non-empty change made of website files and inert Markdown."""
    if (env.get('EVENT') == 'schedule' or env.get('CERTIFY') == 'true'
            or env.get('REF', '').startswith('refs/tags/')):
        return {'py39': 'run'}
    try:
        paths = changed(env.get('BASE_SHA', ''))
    except subprocess.CalledProcessError:
        paths = None
    omit = bool(paths) and all(not sensitive(p) and (p.startswith('website/') or p.endswith('.md')) for p in paths)
    return {'py39': 'omit' if omit else 'run'}


def website(env):
    paths = changed(env.get('BASE_SHA', ''))
    relevant = paths is None or any(re.search(WEBSITE, p) for p in paths)
    candidate = bool(env.get('EVENT') == 'pull_request' and relevant and paths
                     and not any(re.search(GUARDED, p) for p in paths))
    return {'relevant': str(relevant).lower(), 'browser_candidate': str(candidate).lower()}


def main(argv):
    if argv not in (['py39'], ['website']):
        print(__doc__, file=sys.stderr)
        return 2
    outputs = {'py39': py39, 'website': website}[argv[0]](os.environ)
    with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as handle:
        for name, value in outputs.items():
            handle.write('%s=%s\n' % (name, value))
            print('%s=%s' % (name, value))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
