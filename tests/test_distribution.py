"""Distribution checks: the wheel must carry everything `init` needs, and the CLI must be discoverable."""

import hashlib
import importlib.util
import json
import posixpath
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
import venv
import zipfile
from urllib.parse import unquote, urlsplit
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FROZEN_VERIFIER = 'd74ecc8a5e851220cb0e6359f2b226dbcdc63db1bd43830fa952bc61adfd5a9b'
FRAMEWORK_PREFIX = 'ai_sdlc/_framework/'
sys.path.insert(0, str(ROOT / 'scripts'))
import install_skill as installer  # noqa: E402


def inventory():
    return json.loads((ROOT / 'distribution-manifest.json').read_text())


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def install_reviewed_wheel(python, wheel, expected_digest, env, destination):
    if sha256(wheel) != expected_digest:
        raise ValueError('unexpected wheel SHA-256: %s' % wheel.name)
    subprocess.run([str(python), '-I', '-B', '-m', 'pip', '--isolated', '--disable-pip-version-check',
                    'install', '--no-index', '--no-deps', '--no-compile', '--force-reinstall', str(wheel)],
                   env=env, cwd=destination, check=True)


def verify_release_artifacts(output, reference_source, expected_wheel_digest):
    """Exercise release artifacts from clean, explicit inputs in disposable environments."""
    wheel, = (output / 'wheel').glob('*.whl')
    rebuilt, = (output / 'rebuilt').glob('*.whl')
    sdist, = (output / 'sdist').glob('*.tar.gz')
    reference, = (output / 'prospective-baseline').glob('*.whl')
    resources = set(inventory()['wheel_framework'])
    expected_digests = {wheel: expected_wheel_digest, reference: sha256(reference)}
    check = unittest.TestCase()
    check.assertEqual(sha256(wheel), expected_wheel_digest, 'wheel differs from independent builder')
    check.assertEqual(rebuilt.read_bytes(), wheel.read_bytes(), 'sdist rebuild differs from source wheel')
    check.assertEqual(sha256(ROOT / 'scripts/verify_scope.py'), FROZEN_VERIFIER)

    with zipfile.ZipFile(wheel) as archive:
        members = archive.namelist()
        check.assertEqual(len(members), len(set(members)), 'duplicate wheel members')
        check.assertEqual({name[len(FRAMEWORK_PREFIX):] for name in members
                           if name.startswith(FRAMEWORK_PREFIX)}, resources)
        modules = {name for name in members if name.startswith('ai_sdlc/') and
                   not name.startswith(FRAMEWORK_PREFIX)}
        build_inputs = resources | modules | {'pyproject.toml', 'setup.py'}
        for name in resources:
            check.assertEqual(archive.read(FRAMEWORK_PREFIX + name), (ROOT / name).read_bytes(), name)
    with tarfile.open(sdist) as archive:
        files = [member for member in archive.getmembers() if member.isfile() and '/' in member.name]
        members = {member.name.split('/', 1)[1]: member for member in files}
        check.assertEqual(len(members), len(files), 'duplicate sdist files')
        for name in sorted(build_inputs):
            check.assertIn(name, members, 'missing sdist build input')
            with archive.extractfile(members[name]) as stream:
                check.assertEqual(stream.read(), (ROOT / name).read_bytes(), name)

    with tempfile.TemporaryDirectory(prefix='kuwaken-release-') as tmp:
        project = Path(tmp) / 'project'
        project.mkdir()
        env = {key: value for key, value in os.environ.items() if not key.startswith(('GIT_', 'PIP_'))}
        env['PYTHONDONTWRITEBYTECODE'] = '1'
        subprocess.run(['git', 'init', '-q', str(project)], env=env, check=True)
        unrelated = project / 'owner.txt'
        unrelated.write_text('preserve this file\n', encoding='utf-8')
        virtualenv = Path(tmp) / 'venv'
        venv.EnvBuilder(with_pip=True).create(virtualenv)
        python = virtualenv / 'bin/python'
        cli = virtualenv / 'bin/kuwaken'
        package = Path(subprocess.check_output([str(python), '-I', '-c',
                       'import sysconfig; print(sysconfig.get_path("purelib"))'], text=True).strip()) / 'ai_sdlc'
        framework = package / '_framework'

        wrong = Path(tmp) / wheel.name
        shutil.copyfile(wheel, wrong)
        with zipfile.ZipFile(wrong, 'a') as archive:
            archive.comment = b'wrong same-version artifact'
        with check.assertRaisesRegex(ValueError, 'unexpected wheel SHA-256'):
            install_reviewed_wheel(python, wrong, expected_digests[wheel], env, project)
        check.assertFalse(package.exists(), 'wrong wheel reached installation')

        target = ['--repo', str(project), '--target', 'agents']
        for artifact, source, action in ((wheel, ROOT, '--apply'),
                                         (reference, reference_source, '--check'),
                                         (wheel, ROOT, '--check')):
            # The reference is a locally built test fixture, not the authenticated ST-03 wheel.
            install_reviewed_wheel(python, artifact, expected_digests[artifact], env, project)
            for path in framework.rglob('*'):
                if path.is_file():
                    name = path.relative_to(framework)
                    check.assertEqual(path.read_bytes(), (source / name).read_bytes(), str(name))
            expected_resources = json.loads((source / 'distribution-manifest.json').read_text())['wheel_framework']
            check.assertEqual({p.relative_to(framework).as_posix() for p in framework.rglob('*') if p.is_file()},
                              set(expected_resources))
            check.assertEqual(sha256(framework / 'scripts/verify_scope.py'), FROZEN_VERIFIER)
            for name in ('kuwaken', 'ai-sdlc', 'forgi'):
                subprocess.run([str(cli.with_name(name)), '--version'], env=env, cwd=project, check=True)
            subprocess.run([str(cli), 'init', *target, action], env=env, cwd=project, check=True)

        subprocess.run([str(cli), 'init', *target, '--uninstall'], env=env, cwd=project, check=True)
        subprocess.run([str(python), '-I', '-B', '-m', 'pip', '--isolated', '--disable-pip-version-check',
                        'uninstall', '--yes', 'kuwaken'], env=env, cwd=project, check=True)
        check.assertFalse(cli.exists())
        check.assertFalse(package.exists())
        check.assertFalse((project / '.agents/skills/kuwaken').exists())
        check.assertEqual(unrelated.read_text(), 'preserve this file\n')

    print('Offline candidate integrity and prospective replacement/rollback: PASS')
    print('Historical ST-03 upgrade, downgrade and rollback: BLOCKED (original wheel unavailable)')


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
    if len(sys.argv) == 5 and sys.argv[1] == '--verify-release-artifacts':
        verify_release_artifacts(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), sys.argv[4])
    else:
        unittest.main()
