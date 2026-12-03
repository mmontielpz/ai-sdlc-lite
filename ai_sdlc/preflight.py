"""Bounded local capability preflight for the read-only doctor command."""

import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path


_PROVIDERS = ('copilot', 'claude', 'codex')
_VERSION_TIMEOUT = 3
_MAX_OUTPUT = 512
_FIXTURE = "printf 'fixture=capability-preflight\\n'; pwd; printf 'operation=print-and-cwd\\n'"


def _validated_executable(name):
    candidate = shutil.which(name)
    if not candidate:
        return None
    try:
        path = Path(candidate).resolve(strict=True)
        mode = path.stat().st_mode
    except (OSError, RuntimeError):
        return None
    if not stat.S_ISREG(mode) or not os.access(str(path), os.X_OK):
        return None
    return path


def _safe_detail(value):
    value = value.splitlines()[0][:_MAX_OUTPUT] if value else ''
    return value.encode('ascii', 'backslashreplace').decode('ascii')


def _version(path):
    try:
        completed = subprocess.run(
            [str(path), '--version'],
            capture_output=True,
            text=True,
            timeout=_VERSION_TIMEOUT,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if completed.returncode != 0:
        return None
    output = completed.stdout or completed.stderr
    detail = _safe_detail(output)
    return detail or None


def _interpreter():
    implementation = getattr(sys, 'implementation', None)
    name = getattr(implementation, 'name', None)
    version = getattr(implementation, 'version', None)
    if not name or version is None:
        return 'UNKNOWN'
    try:
        rendered = '.'.join(str(part) for part in version[:3])
    except (TypeError, IndexError):
        return 'UNKNOWN'
    return f'{name} {rendered}'


def _shell_result(name, path, cwd):
    args = [str(path)]
    if name == 'bash':
        args += ['--noprofile', '--norc']
    else:
        args += ['--no-config']
    args += ['-c', _FIXTURE]
    try:
        completed = subprocess.run(
            args,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=_VERSION_TIMEOUT,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if completed.returncode != 0:
        return None
    return completed.stdout


def run():
    """Return bounded fact and classification lines without changing the target repository."""
    lines = [f'fact.interpreter={_interpreter()}']
    shells = {name: _validated_executable(name) for name in ('bash', 'fish')}
    for name, path in shells.items():
        if path is None:
            lines.append(f'fact.shell.{name}=UNKNOWN')
            continue
        version = _version(path)
        lines.append(f'fact.shell.{name}=OBSERVED ({path})')
        lines.append(f'fact.shell.{name}.version={version or "UNKNOWN"}')

    if shells['bash'] is None or shells['fish'] is None:
        lines.append('classification.shell.semantic_equivalence=UNKNOWN')
    else:
        with tempfile.TemporaryDirectory(prefix='kuwaken-preflight-') as fixture:
            results = {
                name: _shell_result(name, path, fixture)
                for name, path in shells.items()
            }
        equivalent = results['bash'] is not None and results['bash'] == results['fish']
        lines.append(
            'classification.shell.semantic_equivalence='
            + ('PASS' if equivalent else 'UNKNOWN')
        )

    for name in _PROVIDERS:
        path = _validated_executable(name)
        if path is None:
            lines.append(f'fact.provider.{name}.executable=UNKNOWN')
            lines.append(f'fact.provider.{name}.version=UNKNOWN')
            continue
        lines.append(f'fact.provider.{name}.executable=OBSERVED ({path})')
        lines.append(f'fact.provider.{name}.version={_version(path) or "UNKNOWN"}')

    lines.append('fact.permission_context=UNKNOWN')
    lines.append('classification.enforcement=UNKNOWN')
    lines.append('note=disposable fixture results apply only to this fixture, operation and execution context')
    return lines
