"""Bounded local capability preflight for the read-only doctor command.

Observed facts (`fact.*`) are kept apart from classifications (`classification.*`). Nothing here reads
credentials, calls a model or network service, or changes provider configuration or permissions."""

import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from .initializer import NATIVE_LAUNCHERS

_TIMEOUT = 3
_MAX_CAPTURE = 4096
_MAX_DETAIL = 128
_FIXTURE_ID = 'fixture=capability-preflight'
_FIXTURE_OP = 'operation=print-and-cwd'
_FIXTURE = f"printf '{_FIXTURE_ID}\\n'; pwd; printf '{_FIXTURE_OP}\\n'"
_VERSION_NUMBER = re.compile(r'(?<![0-9.])[0-9]+(?:\.[0-9]+){1,3}(?![0-9]|\.[0-9])')
_USAGE = 'usage: python3 -m ai_sdlc doctor preflight [--declared LAUNCHER=VERSION ...]'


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


def _safe_text(value):
    """First line only, printable ASCII only, bounded: no terminal control or escape sequences survive."""
    lines = (value or '').splitlines()
    line = lines[0][:_MAX_DETAIL] if lines else ''
    return ''.join(c if ' ' <= c <= '~' else '?' for c in line)


def _decode(data):
    try:
        return data.decode('utf-8')
    except UnicodeDecodeError:
        return None


def _bounded_run(args, cwd=None, env=None, timeout=_TIMEOUT, limit=_MAX_CAPTURE):
    """Run an argument vector (never a shell string) with a time and capture limit.

    Returns (status, stdout, stderr) with status OK, NONZERO, TIMEOUT, OUTPUT_LIMIT or ERROR. At most
    limit + 1 bytes are read from each stream; a process that exceeds the limit is killed."""
    try:
        proc = subprocess.Popen(args, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, shell=False)
    except (OSError, ValueError):
        return 'ERROR', b'', b''
    captured = {'out': b'', 'err': b''}

    def reader(key, stream):
        try:
            captured[key] = stream.read(limit + 1)
        except (OSError, ValueError):
            pass

    threads = [threading.Thread(target=reader, args=(key, stream), daemon=True)
               for key, stream in (('out', proc.stdout), ('err', proc.stderr))]
    for thread in threads:
        thread.start()
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if any(len(data) > limit for data in captured.values()) or not any(t.is_alive() for t in threads):
            break
        time.sleep(0.005)
    status = 'OK'
    if any(len(data) > limit for data in captured.values()):
        status = 'OUTPUT_LIMIT'
    elif any(t.is_alive() for t in threads):
        status = 'TIMEOUT'
    else:
        try:
            proc.wait(timeout=max(0.05, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            status = 'TIMEOUT'
    if status != 'OK':
        try:
            proc.kill()
        except OSError:
            pass
    try:
        proc.wait(timeout=1)
    except subprocess.TimeoutExpired:
        pass
    for stream in (proc.stdout, proc.stderr):
        try:
            stream.close()
        except (OSError, ValueError):
            pass
    if status == 'OK' and proc.returncode != 0:
        status = 'NONZERO'
    return status, captured['out'], captured['err']


def _version_probe(path):
    """Run only `<validated executable> --version`. Returns (probe status, sanitized first line or None)."""
    status, out, err = _bounded_run([str(path), '--version'])
    if status != 'OK':
        return status, None
    text = _decode(out if out.strip() else err)
    if text is None:
        return 'ENCODING', None
    detail = _safe_text(text.strip())
    return ('OK', detail) if detail else ('EMPTY', None)


def _version_number(detail):
    match = _VERSION_NUMBER.search(detail or '')
    return match.group(0) if match else None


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
    return _safe_text(f'{name} {rendered}')


def _shell_fixture(name, path, cwd):
    """Run the fixed fixture in one shell. Returns (status, decoded stdout or None)."""
    args = [str(path), '--noprofile', '--norc'] if name == 'bash' else [str(path), '--no-config']
    env = {'PATH': os.environ.get('PATH', ''), 'LC_ALL': 'C', 'HOME': cwd}
    status, out, _ = _bounded_run(args + ['-c', _FIXTURE], cwd=cwd, env=env)
    if status != 'OK':
        return status, None
    text = _decode(out)
    return ('OK', text) if text is not None else ('ENCODING', None)


def _normalize_fixture(output, fixture_dir):
    """Reduce raw fixture output to semantic fields, or None when it is not the expected fixture output.

    Interpreter-specific rendering (logical versus physical working directory) is compared by file identity."""
    if output is None:
        return None
    lines = output.splitlines()
    if len(lines) != 3 or lines[0] != _FIXTURE_ID or lines[2] != _FIXTURE_OP:
        return None
    try:
        in_fixture = os.path.samefile(lines[1], fixture_dir)
    except (OSError, ValueError):
        return None
    return (lines[0], in_fixture, lines[2])


def _classify_equivalence(bash, fish):
    """PASS only for two well-formed, semantically equal results in the fixture; UNKNOWN when either is
    missing or malformed (including identical malformed output); MISMATCH when both are well formed but differ."""
    if bash is None or fish is None:
        return 'UNKNOWN'
    if bash != fish:
        return 'MISMATCH'
    return 'PASS' if bash[1] else 'UNKNOWN'


def _classify_identity(binary_number, declared):
    if binary_number is None or declared is None:
        return 'UNKNOWN'
    return 'MATCH' if binary_number == declared else 'MISMATCH'


def _prerequisites(python_ok, git_present, fixture_available):
    """Stage-specific classification. Delivery facts never feed the implementation result."""
    if not python_ok or not git_present:
        implementation = 'BLOCKED'
    elif not fixture_available:
        implementation = 'UNKNOWN'
    else:
        implementation = 'READY'
    return {'implementation': implementation, 'acceptance': 'UNKNOWN', 'delivery': 'UNKNOWN'}


def parse_arguments(args):
    """Return {launcher: declared version} for `--declared LAUNCHER=VERSION` pairs, or None if invalid."""
    from .adapters import VERSION_RE

    declared = {}
    index = 0
    while index < len(args):
        if args[index] != '--declared' or index + 1 >= len(args):
            return None
        launcher, _, version = args[index + 1].partition('=')
        if launcher not in NATIVE_LAUNCHERS or not VERSION_RE.match(version) or launcher in declared:
            return None
        declared[launcher] = version
        index += 2
    return declared


def usage():
    return _USAGE


def run(declared=None):
    """Return bounded fact and classification lines without changing the target repository."""
    from .cli import MIN_PYTHON

    declared = declared or {}
    lines = [f'fact.interpreter={_interpreter()}']
    shells = {name: _validated_executable(name) for name in ('bash', 'fish')}
    for name, path in shells.items():
        if path is None:
            lines.append(f'fact.shell.{name}=UNKNOWN')
            continue
        lines.append(f'fact.shell.{name}=OBSERVED ({_safe_text(str(path))})')
        status, detail = _version_probe(path)
        lines.append(f'fact.shell.{name}.version={detail or "UNKNOWN"}')
        lines.append(f'fact.shell.{name}.version_probe={status}')

    fixture_available = False
    if shells['bash'] is None or shells['fish'] is None:
        equivalence = 'UNKNOWN'
    else:
        results = {}
        try:
            with tempfile.TemporaryDirectory(prefix='kuwaken-preflight-') as fixture:
                fixture_available = True
                for name, path in shells.items():
                    status, output = _shell_fixture(name, path, fixture)
                    results[name] = _normalize_fixture(output, fixture)
                    lines.append(f'fact.shell.{name}.fixture_run={status}')
                    lines.append(f'fact.shell.{name}.fixture_output='
                                 + ('WELL_FORMED' if results[name] else 'MALFORMED_OR_UNAVAILABLE'))
        except OSError:
            lines.append('fact.fixture=UNAVAILABLE')
        equivalence = _classify_equivalence(results.get('bash'), results.get('fish')) if results else 'UNKNOWN'
    lines.append(f'classification.shell.semantic_equivalence={equivalence}')

    git_present = _validated_executable('git') is not None
    lines.append(f'fact.git.executable={"OBSERVED" if git_present else "UNKNOWN"}')

    for launcher, (adapter, _target) in NATIVE_LAUNCHERS.items():
        prefix = f'fact.provider.{launcher}'
        lines.append(f'{prefix}.adapter={adapter}')
        path = _validated_executable(launcher)
        binary_number = None
        if path is None:
            lines.append(f'{prefix}.executable=UNKNOWN')
            lines.append(f'{prefix}.version=UNKNOWN')
        else:
            lines.append(f'{prefix}.executable=OBSERVED ({_safe_text(str(path))})')
            status, detail = _version_probe(path)
            lines.append(f'{prefix}.version={detail or "UNKNOWN"}')
            lines.append(f'{prefix}.version_probe={status}')
            binary_number = _version_number(detail)
        lines.append(f'{prefix}.session_declared_version={declared.get(launcher, "UNKNOWN")}')
        lines.append(f'classification.provider.{launcher}.identity='
                     + _classify_identity(binary_number, declared.get(launcher)))

    stages = _prerequisites(sys.version_info[:2] >= MIN_PYTHON, git_present, fixture_available)
    for stage, state in stages.items():
        lines.append(f'classification.prerequisite.{stage}={state}')
    lines.append('note=delivery and acceptance prerequisites are not inspected here and never block implementation')
    lines.append('fact.permission_context=UNKNOWN')
    lines.append('classification.enforcement=UNKNOWN')
    lines.append('note=disposable fixture results apply only to this fixture, operation and execution context')
    return lines
