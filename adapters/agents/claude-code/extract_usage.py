#!/usr/bin/env python3
"""Turn one Claude Code session transcript into a provider-neutral measurement fragment.

EXPERIMENTAL. Offline, stdlib only, read-only. It reads exactly the file named by --transcript and never searches
for sessions. It keeps counts, model identifiers, a client version, timestamps and digests; message text, tool
inputs, tool results, paths and branch names are never written. The transcript layout is not a stable provider
interface: an unrecognised shape is refused rather than counted as zero. See docs/MEASUREMENT_CONTRACT.md.

  python3 -I extract_usage.py --transcript FILE --out FRAGMENT [--since TS] [--until TS] [--final]

The window is half open: an entry at --since is inside, an entry at --until is outside. A response with entries on
both sides is refused. A transcript cannot show that it holds every model call, tool call or subagent, so every
quantity is `partial`. --final only states that the attempt ended; it does not establish completeness.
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
CONVENTION = 'claude-code-transcript.usage-per-message-id.v2'
MAX_BYTES = 256 * 1024 * 1024
IDENT = re.compile(r'[A-Za-z0-9][A-Za-z0-9._+-]{0,95}')
USAGE_FIELDS = {
    'uncached_input_tokens': 'input_tokens', 'cache_write_tokens': 'cache_creation_input_tokens',
    'cache_read_tokens': 'cache_read_input_tokens', 'output_tokens': 'output_tokens',
}
SUBAGENT_TOOLS = ('Agent', 'Task')
KNOWN_BLOCKS = ('text', 'thinking', 'redacted_thinking', 'tool_use')
CACHE_PARTS = ('ephemeral_5m_input_tokens', 'ephemeral_1h_input_tokens')


class Refused(Exception):
    pass


def _time(text):
    try:
        return datetime.datetime.strptime(text, '%Y-%m-%dT%H:%M:%S.%fZ' if '.' in text else '%Y-%m-%dT%H:%M:%SZ')
    except (TypeError, ValueError):
        raise Refused('invalid_timestamp') from None


def _ident(value):
    return value if isinstance(value, str) and IDENT.fullmatch(value) else None


def _is_count(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _unique_fields(pairs):
    found = dict(pairs)
    if len(found) != len(pairs):
        raise Refused('duplicate_field')
    return found


def _constant(_name):
    raise Refused('malformed_transcript')


def _counts(usage):
    """The four disjoint token counts of one response, refusing a missing or self-contradicting value."""
    counts = {name: usage.get(field) for name, field in USAGE_FIELDS.items()}
    if not all(_is_count(value) for value in counts.values()):
        raise Refused('missing_usage')
    breakdown = usage.get('cache_creation')
    if breakdown is not None:
        if not isinstance(breakdown, dict) or not all(_is_count(value) for value in breakdown.values()):
            raise Refused('contradictory_usage')
        total, parts = counts['cache_write_tokens'], sum(breakdown.values())
        if parts > total or (all(part in breakdown for part in CACHE_PARTS) and parts != total):
            raise Refused('contradictory_usage')
    return counts


def _read_tools(content, identifier, tools):
    """Record this entry's tool calls. False when its structure cannot show all of them."""
    if not isinstance(content, list):
        return False
    understood = True
    for block in content:
        if not isinstance(block, dict) or block.get('type') not in KNOWN_BLOCKS:
            understood = False
            if isinstance(block, dict) and str(block.get('type', '')).endswith('tool_use'):
                continue
        elif block['type'] == 'tool_use':
            call, name = block.get('id'), block.get('name')
            if not (isinstance(call, str) and call and isinstance(name, str) and name):
                raise Refused('invalid_tool_call')
            if tools.setdefault(call, (identifier, name)) != (identifier, name):
                raise Refused('contradictory_tool_call')
    return understood


def extract(data, since=None, until=None, final=False, recorded_at=None):
    """Return a fragment for the transcript bytes. Responses wholly outside [since, until) are ignored."""
    low, high = _time(since) if since else None, _time(until) if until else None
    if low and high and high <= low:
        raise Refused('invalid_window')
    lines = data.split(b'\n')
    tail = lines.pop()  # a live transcript may end in a partly written line; it is left out, never guessed
    if tail and final:
        raise Refused('truncated_transcript')
    digest = hashlib.sha256()
    responses, tools, sides, structured = {}, {}, {}, {}
    versions, sessions, stamps, server_tools = set(), set(), [], set()
    for raw in lines:
        if not raw.strip():
            continue
        try:
            entry = json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_fields, parse_constant=_constant)
            kind = entry.get('type')
        except (UnicodeDecodeError, ValueError, AttributeError, RecursionError):
            raise Refused('malformed_transcript') from None
        if kind not in ('assistant', 'user'):
            continue
        stamp = entry.get('timestamp')
        moment = _time(stamp)
        session = entry.get('sessionId')
        if 'session_id' in entry and entry['session_id'] != session:
            raise Refused('contradictory_session')
        inside = not ((low and moment < low) or (high and moment >= high))
        if inside:
            sessions.add(session)
            digest.update(raw + b'\n')
            stamps.append((moment, stamp))
        if kind != 'assistant':
            continue
        message = entry.get('message')
        if not isinstance(message, dict):
            raise Refused('unrecognized_entry')
        usage, identifier = message.get('usage'), message.get('id')
        if message.get('model') == '<synthetic>':  # client-generated notices are not provider responses
            if isinstance(usage, dict) and any(usage.get(field) for field in USAGE_FIELDS.values()):
                raise Refused('contradictory_usage')
            continue
        model = _ident(message.get('model'))
        if not isinstance(usage, dict) or not isinstance(identifier, str) or not identifier or model is None:
            raise Refused('unrecognized_entry')
        sides.setdefault(identifier, set()).add(inside)
        if len(sides[identifier]) > 1:
            raise Refused('ambiguous_window_split')  # counting it on either side could count it twice
        # one response spans several entries, and all of them must state the same model and usage
        stated = (model, _counts(usage))
        if responses.setdefault(identifier, stated) != stated:
            raise Refused('contradictory_usage')
        shown = _read_tools(message.get('content'), identifier, tools)
        structured.setdefault(identifier, []).append(shown)
        server = usage.get('server_tool_use')
        if server is not None and (not isinstance(server, dict) or any(server.values())):
            server_tools.add(identifier)  # provider-side tool calls are not itemised in the content
        version = _ident(entry.get('version'))
        if inside and version:
            versions.add(version)
    counted = [identifier for identifier, side in sides.items() if True in side]
    if not counted:
        raise Refused('no_model_responses')  # nothing observed is unknown, not zero
    if len(sessions) != 1 or not isinstance(next(iter(sessions)), str):
        raise Refused('mixed_sessions')
    wanted = set(counted)
    calls = [name for identifier, name in tools.values() if identifier in wanted]
    observed = any(any(structured[identifier]) for identifier in counted)
    itemised = all(all(structured[identifier]) for identifier in counted) and not server_tools & wanted

    def lower_bound(value):
        return {'value': value, 'source': 'claude-code-transcript', 'coverage': 'partial'}

    usage = {name: lower_bound(sum(responses[i][1][name] for i in counted)) for name in USAGE_FIELDS}
    usage['model_responses'] = lower_bound(len(counted))
    for name, value in (('tool_calls', len(calls)), ('subagents', sum(c in SUBAGENT_TOOLS for c in calls))):
        usage[name] = lower_bound(value) if observed else {'unknown': 'not_recorded'}
    limitations = ['completeness-not-established', 'provider-usage-top-level-fields-only',
                   'subagent-usage-not-included', 'transcript-layout-not-a-stable-interface']
    if not itemised:
        limitations.append('tool-structure-incomplete')
    limitations.append('final-window-declared-by-operator' if final else 'usage-after-snapshot-excluded')
    stamps.sort()
    return {
        'schema': SCHEMA,
        'recorded_at': recorded_at or datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'attempt': {
            'provider': 'anthropic', 'agent': 'claude-code',
            'models': sorted({responses[i][0] for i in counted}),
            'agent_version': versions.pop() if len(versions) == 1 else 'unknown',
            'session_ref': 's-' + hashlib.sha256(next(iter(sessions)).encode('utf-8')).hexdigest()[:24],
            'started_at': stamps[0][1], 'ended_at': stamps[-1][1] if final else 'unknown',
        },
        'usage': usage,
        'response_refs': sorted('r-' + hashlib.sha256(i.encode('utf-8', 'surrogatepass')).hexdigest()[:32]
                                for i in counted),
        'limitations': sorted(limitations),
        'sources': [{'id': 'claude-code-transcript', 'kind': 'provider-transcript', 'convention': CONVENTION,
                     'collected_by': 'tool', 'evidence': ['claude-code-transcript-window']}],
        'evidence': [{'id': 'claude-code-transcript-window', 'kind': 'transcript-window',
                      'sha256': digest.hexdigest(), 'classification': 'CONFIDENTIAL', 'index_ref': 'none'}],
    }


class _Parser(argparse.ArgumentParser):
    def error(self, message):  # the default message repeats argument values
        self.exit(2, 'EXTRACT-REFUSED: usage\n')


def main(argv=None):
    parser = _Parser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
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
        if any((parent / '.git').exists() or all((parent / n).exists() for n in ('HEAD', 'objects', 'refs'))
               for parent in out.parents):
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
