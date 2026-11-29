#!/usr/bin/env python3
"""Turn one Claude Code session transcript into a provider-neutral measurement fragment.

EXPERIMENTAL. Offline, stdlib only, read-only. It reads exactly the file named by --transcript and never searches
for sessions. It keeps counts, model identifiers, a client version, timestamps and digests; message text, tool
inputs, tool results, paths and branch names are never written. The transcript layout is not a stable provider
interface: an unrecognised shape is refused rather than counted as zero. See docs/MEASUREMENT_CONTRACT.md.

  python3 -I extract_usage.py --transcript FILE --out FRAGMENT [--since TS] [--until TS] [--final]
"""

import argparse
import datetime
import hashlib
import json
import os
import re
import sys
from pathlib import Path

SCHEMA = 'ai-sdlc-measurement-fragment/1'
CONVENTION = 'claude-code-transcript.usage-per-message-id.v1'
MAX_BYTES = 256 * 1024 * 1024
IDENT = re.compile(r'[A-Za-z0-9][A-Za-z0-9._+-]{0,95}')
USAGE_FIELDS = {
    'uncached_input_tokens': 'input_tokens', 'cache_write_tokens': 'cache_creation_input_tokens',
    'cache_read_tokens': 'cache_read_input_tokens', 'output_tokens': 'output_tokens',
}
SUBAGENT_TOOLS = ('Agent', 'Task')


class Refused(Exception):
    pass


def _time(text):
    try:
        return datetime.datetime.strptime(text, '%Y-%m-%dT%H:%M:%S.%fZ' if '.' in text else '%Y-%m-%dT%H:%M:%SZ')
    except (TypeError, ValueError):
        raise Refused('invalid_timestamp') from None


def _ident(value):
    return value if isinstance(value, str) and IDENT.fullmatch(value) else None


def extract(data, since=None, until=None, final=False, recorded_at=None):
    """Return a fragment for the transcript bytes. Entries outside [since, until] are ignored."""
    low, high = _time(since) if since else None, _time(until) if until else None
    lines = data.split(b'\n')
    tail = lines.pop()  # a live transcript may end in a partly written line; it is left out, never guessed
    if tail and final:
        raise Refused('truncated_transcript')
    digest = hashlib.sha256()
    responses, tools, models, versions, sessions, stamps = {}, {}, set(), set(), set(), []
    for raw in lines:
        if not raw.strip():
            continue
        try:
            entry = json.loads(raw.decode('utf-8'))
            kind = entry.get('type')
        except (UnicodeDecodeError, ValueError, AttributeError, RecursionError):
            raise Refused('malformed_transcript') from None
        if kind not in ('assistant', 'user'):
            continue
        stamp = entry.get('timestamp')
        moment = _time(stamp)
        if (low and moment < low) or (high and moment > high):
            continue
        digest.update(raw + b'\n')
        stamps.append((moment, stamp))
        sessions.add(entry.get('sessionId'))
        if kind != 'assistant':
            continue
        message = entry.get('message')
        if not isinstance(message, dict):
            raise Refused('unrecognized_entry')
        if message.get('model') == '<synthetic>':  # client-generated notices are not provider responses
            continue
        usage, identifier = message.get('usage'), message.get('id')
        if not isinstance(usage, dict) or not isinstance(identifier, str):
            raise Refused('unrecognized_entry')
        counts = {name: usage.get(field) for name, field in USAGE_FIELDS.items()}
        if any(not isinstance(v, int) or isinstance(v, bool) or v < 0 for v in counts.values()):
            raise Refused('missing_usage')
        responses[identifier] = counts  # one response spans several lines; the last one states its usage
        model, version = _ident(message.get('model')), _ident(entry.get('version'))
        if model is None:
            raise Refused('unrecognized_entry')
        models.add(model)
        if version:
            versions.add(version)
        content = message.get('content')
        for block in content if isinstance(content, list) else ():
            if isinstance(block, dict) and block.get('type') == 'tool_use':
                tools[block.get('id')] = block.get('name')
    if not responses:
        raise Refused('no_model_responses')  # nothing observed is unknown, not zero
    if len(sessions) != 1 or not isinstance(next(iter(sessions)), str):
        raise Refused('mixed_sessions')
    subagents = sum(name in SUBAGENT_TOOLS for name in tools.values())
    # Subagent responses are stored elsewhere, so a session that delegated has incomplete totals.
    coverage = 'complete' if final and not subagents else 'partial'
    usage = {name: {'value': sum(item[name] for item in responses.values()), 'source': 'claude-code-transcript',
                    'coverage': coverage} for name in USAGE_FIELDS}
    for name, value, level in (('model_responses', len(responses), coverage),
                               ('tool_calls', len(tools), coverage),
                               ('subagents', subagents, 'complete' if final else 'partial')):
        usage[name] = {'value': value, 'source': 'claude-code-transcript', 'coverage': level}
    limitations = ['provider-usage-top-level-fields-only', 'transcript-layout-not-a-stable-interface']
    if not final:
        limitations.append('usage-after-snapshot-excluded')
    if subagents:
        limitations.append('subagent-usage-not-included')
    stamps.sort()
    return {
        'schema': SCHEMA,
        'recorded_at': recorded_at or datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'attempt': {
            'provider': 'anthropic', 'agent': 'claude-code', 'models': sorted(models),
            'agent_version': versions.pop() if len(versions) == 1 else 'unknown',
            'session_ref': 's-' + hashlib.sha256(next(iter(sessions)).encode('utf-8')).hexdigest()[:24],
            'started_at': stamps[0][1], 'ended_at': stamps[-1][1] if final else 'unknown',
        },
        'usage': usage,
        'limitations': limitations,
        'sources': [{'id': 'claude-code-transcript', 'kind': 'provider-transcript', 'convention': CONVENTION,
                     'collected_by': 'tool', 'evidence': ['claude-code-transcript-window']}],
        'evidence': [{'id': 'claude-code-transcript-window', 'kind': 'transcript-window',
                      'sha256': digest.hexdigest(), 'classification': 'CONFIDENTIAL', 'index_ref': 'none'}],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     allow_abbrev=False)
    parser.add_argument('--transcript', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--since')
    parser.add_argument('--until')
    parser.add_argument('--final', action='store_true',
                        help='operator statement that the window holds the whole, ended attempt')
    args = parser.parse_args(argv)
    try:
        path = Path(args.transcript)
        if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
            raise Refused('unreadable_transcript')
        out = Path(args.out).expanduser().resolve()
        if any((parent / '.git').exists() for parent in out.parents):
            raise Refused('confidential_output_in_repository')
        text = json.dumps(extract(path.read_bytes(), args.since, args.until, args.final),
                          indent=2, sort_keys=True) + '\n'
        flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, 'O_NOFOLLOW', 0)
        with os.fdopen(os.open(Path(args.out).expanduser(), flags, 0o600), 'w') as stream:
            stream.write(text)
    except Refused as refusal:
        sys.stderr.write('EXTRACT-REFUSED: %s\n' % refusal)
        return 2
    except Exception:  # fail closed; never echo transcript content
        sys.stderr.write('EXTRACT-REFUSED: read_or_write_failure\n')
        return 2
    sys.stdout.write('measurement fragment written\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
