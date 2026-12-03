"""Distribution checks: the wheel must carry everything `init` needs, and the CLI must be discoverable."""

import importlib.util
import json
import posixpath
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from urllib.parse import unquote, urlsplit
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import install_skill as installer  # noqa: E402


def inventory():
    return json.loads((ROOT / 'distribution-manifest.json').read_text())


class PackageDataTests(unittest.TestCase):
    def test_exact_default_and_explicit_sources(self):
        content, _ = installer.bundle_content()
        expected_refs = {
            'references/INDEX.md',
            'references/practices/architecture-and-design.md',
            'references/practices/quality-and-security.md',
            'references/practices/reliability-and-devops.md',
            'references/use-cases/repository-audit.md',
            'references/use-cases/repository-migration.md',
            'references/use-cases/website-engineering.md',
        }
        self.assertEqual(set(content), {'SKILL.md', 'framework/README.md', 'framework/LICENSE',
                                        '.install-manifest.json', *expected_refs})
        manifest = inventory()
        self.assertEqual(set(manifest['project']), set(content) - {installer.MANIFEST})
        for target, source in manifest['project'].items():
            self.assertIn(source, manifest['wheel_framework'])
            self.assertEqual(content[target], (ROOT / source).read_bytes())
        self.assertEqual(json.loads(content[installer.MANIFEST])['format'], 2)

    def test_offline_document_links_resolve(self):
        resources = set(inventory()['wheel_framework'])
        for name in resources:
            if not name.endswith('.md') or name == 'templates/skill-outcomes-link.md':
                continue  # this stub resolves relative to its installed project destination
            for link in re.findall(r'\[[^\]\n]+\]\(([^)\s]+)\)', (ROOT / name).read_text(encoding='utf-8')):
                url = urlsplit(link)
                if not url.scheme and not url.netloc and url.path:
                    target = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(url.path)))
                    self.assertIn(target, resources, (name, link))

    def test_markdown_cannot_expand_install(self):
        from unittest.mock import patch
        original = installer.reference_bytes
        def with_extra_link(name):
            data = original(name)
            return data + b'\n[More](ROADMAP.md)\n' if name.endswith('/SKILL.md') else data
        with patch.object(installer, 'reference_bytes', with_extra_link):
            self.assertEqual(set(installer.payload()), set(inventory()['project']))

class VersionAndSkillTests(unittest.TestCase):
    def run_cli(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        return subprocess.run([sys.executable, '-B', '-m', 'ai_sdlc', *args], cwd=ROOT, env=env,
                              capture_output=True, text=True)

    def test_version_flag(self):
        for flag in ('--version', '-V', 'version'):
            done = self.run_cli(flag)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertRegex(done.stdout, r'^kuwaken \S+ \((source tree|installed package (?:kuwaken|forgi-sdlc|ai-sdlc-lite))\)\n$')
            self.assertEqual(done.stderr, '')
        self.assertEqual(self.run_cli('--version', 'extra').returncode, 2)
        self.assertIn('--version', self.run_cli('--help').stdout)

    def test_version_matches_pyproject_and_package_init(self):
        import ai_sdlc
        pyproject = (ROOT / 'pyproject.toml').read_text(encoding='utf-8')
        match = re.search(r'^version\s*=\s*"([^"]+)"', pyproject, re.M)
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), ai_sdlc.__version__)
        done = self.run_cli('--version')
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(done.stdout.startswith(f'kuwaken {ai_sdlc.__version__} '), done.stdout)

    def test_forgi_distribution_and_dual_cli_entrypoints(self):
        pyproject = (ROOT / 'pyproject.toml').read_text(encoding='utf-8')
        self.assertIn('name = "kuwaken"', pyproject)
        self.assertIn('forgi = "ai_sdlc.cli:main"', pyproject)
        self.assertIn('ai-sdlc = "ai_sdlc.cli:main"', pyproject)

    def test_skill_names_the_cli_and_forbids_self_install(self):
        skill = (ROOT / installer.SKILL / 'SKILL.md').read_text(encoding='utf-8')
        for needle in ('ai-sdlc doctor', 'matching offline wheel', 'Do not install packages',
                       'result-template', 'init --repo . --check'):
            self.assertIn(needle, skill)

    def test_quickstart_documents_offline_wheel_install(self):
        guide = (ROOT / 'docs' / 'QUICKSTART.md').read_text(encoding='utf-8')
        self.assertIn('pip wheel --no-build-isolation --no-deps', guide)
        self.assertIn('pip install --no-index --no-deps', guide)

    def test_skill_install_guidance_does_not_depend_on_unbundled_files(self):
        content, _ = installer.bundle_content()
        skill = content['SKILL.md'].decode('utf-8')
        self.assertNotIn('framework/docs/QUICKSTART.md', skill)
        self.assertIn('ask the operator for the matching offline wheel', skill)


@unittest.skipUnless(importlib.util.find_spec('setuptools'), 'setuptools is required to build the wheel')
class BuiltWheelTests(unittest.TestCase):
    def test_wheel_installs_the_skill_without_the_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            source = tmp / 'src'
            shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns(
                '.git', '.venv', 'node_modules', '__pycache__', 'build', '*.egg-info', 'dist'))
            stale = source / 'build/lib/ai_sdlc/_framework/tasks/old/RESULT.md'
            stale.parent.mkdir(parents=True)
            stale.write_text('prior build residue')
            (source / 'ai_sdlc/local_only.py').write_text('# local build residue')
            built = subprocess.run([sys.executable, '-m', 'pip', 'wheel', '--no-index', '--no-build-isolation', '--no-deps',
                                    '-q', '-w', str(tmp / 'dist'), str(source)], capture_output=True, text=True)
            if built.returncode != 0:
                self.fail('wheel build failed: ' + built.stderr[-600:])
            wheel = next((tmp / 'dist').glob('*.whl'))
            site = tmp / 'site'
            with zipfile.ZipFile(wheel) as archive:
                self.assertEqual([n for n in archive.namelist() if 'website' in Path(n).parts or 'node_modules' in Path(n).parts], [])
                prefix = 'ai_sdlc/_framework/'
                members = {n[len(prefix):] for n in archive.namelist() if n.startswith(prefix)}
                self.assertEqual(members, set(inventory()['wheel_framework']))
                self.assertNotIn('ai_sdlc/local_only.py', archive.namelist())
                self.assertEqual(archive.read(prefix + 'scripts/verify_scope.py'),
                                 (ROOT / 'scripts/verify_scope.py').read_bytes())
                archive.extractall(site)
            shutil.rmtree(source)  # nothing of the checkout may remain reachable
            repo = tmp / 'project'
            repo.mkdir()
            env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
            env['PYTHONPATH'] = str(site)
            subprocess.run(['git', '-C', str(repo), 'init', '-q'], env=env, check=True)
            launchers = tmp / 'bin'
            launchers.mkdir()
            claude = launchers / 'claude'
            claude.write_text('#!/bin/sh\nexit 97\n')
            claude.chmod(0o755)
            env['PATH'] = str(launchers)
            for command in (['doctor'], ['--version'], ['adapter', 'validate'],
                            ['init'], ['init'],
                            ['init', '--repo', str(repo), '--target', 'claude-code', '--check']):
                command_env = env if command[0] != 'doctor' else {**env, 'PATH': os.environ['PATH']}
                done = subprocess.run([sys.executable, '-B', '-m', 'ai_sdlc', *command], cwd=repo, env=command_env,
                                      capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, ' '.join(command) + done.stdout + done.stderr)
            self.assertIn(b'/.claude/skills/kuwaken/\n', (repo / '.git/info/exclude').read_bytes())
            self.assertTrue((repo / '.claude' / 'skills' / 'kuwaken' / 'SKILL.md').is_file())
            self.assertTrue((repo / '.claude' / 'skills' / 'kuwaken' / 'references' / 'INDEX.md').is_file())
            self.assertTrue((repo / '.claude' / 'skills' / 'kuwaken' / 'references' / 'use-cases' / 'repository-migration.md').is_file())


class RepositoryPublicIdentityTest(unittest.TestCase):
    """Guard active public-facing repository files against obsolete identity regressions.

    Legitimate compatibility aliases (pyproject.toml, scripts/install_skill.py),
    frozen /1 schema identifiers, internal Python namespace (ai_sdlc), and
    historical records (CHANGELOG.md, QUALIFICATION*.md, tasks/) are intentionally
    excluded from these active-surface checks.
    """

    ACTIVE_PUBLIC_DOCS = (
        '.github/ISSUE_TEMPLATE/config.yml',
        'README.md',
        'CONTRIBUTING.md',
        'SECURITY.md',
        'AGENTS.md',
        'WORKFLOW.md',
        'RESULT_CONTRACT.md',
        'VISION.md',
        'ARCHITECTURE.md',
        'docs/PUBLIC_ROADMAP.md',
        'docs/QUICKSTART.md',
        'docs/EXPERIENCE_CONTRACT.md',
        'docs/MEASUREMENT_CONTRACT.md',
        'docs/research/RESEARCH_AGENDA.md',
        'templates/RESULT.md',
        'adapters/README.md',
        'website/README.md',
        'website/scripts/brand-png.mjs',
        '.agents/skills/kuwaken/references/INDEX.md',
    )

    def test_active_public_surfaces_use_canonical_urls_and_cli(self):
        legacy_url = re.compile(
            r'https://(?:github\.com/mmontielpz/ai-sdlc-lite|mmontielpz\.github\.io/ai-sdlc-lite)\b'
        )
        legacy_cli = re.compile(
            r'\b(?:ai-sdlc|forgi)\s+(?:verify|init|baseline|doctor|result-template|status|delivery|measure|experience)\b'
        )
        legacy_heading = re.compile(
            r'^#\s+(?:Working with AI-SDLC Lite|AI-SDLC Lite\b|Agent operating contract \(FORGI\)|FORGI Contextual)',
            re.MULTILINE,
        )
        violations = []
        for rel in self.ACTIVE_PUBLIC_DOCS:
            text = (ROOT / rel).read_text(encoding='utf-8')
            for label, rx in (
                ('legacy repo/Pages URL', legacy_url),
                ('legacy primary CLI invocation', legacy_cli),
                ('obsolete public heading', legacy_heading),
            ):
                for m in rx.finditer(text):
                    line_no = text[:m.start()].count('\n') + 1
                    violations.append(f'{rel}:{line_no} [{label}] {m.group(0)!r}')
        self.assertEqual(violations, [], 'Obsolete public identity found:\n' + '\n'.join(violations))

    def test_github_security_and_readme_canonical_links(self):
        issue_cfg = (ROOT / '.github/ISSUE_TEMPLATE/config.yml').read_text(encoding='utf-8')
        self.assertIn('https://github.com/mmontielpz/kuwaken/security/advisories/new', issue_cfg)
        security = (ROOT / 'SECURITY.md').read_text(encoding='utf-8')
        self.assertIn('https://github.com/mmontielpz/kuwaken/security/advisories/new', security)
        self.assertIn('2.0.0a1', security)
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn('https://mmontielpz.github.io/kuwaken/', readme)
        self.assertIn('kuwaken verify --repo', readme)


if __name__ == '__main__':
    unittest.main()
