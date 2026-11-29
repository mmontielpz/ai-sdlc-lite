"""Measurement records `ai-sdlc-measurement/1`: create, import, validate, aggregate and export.

EXPERIMENTAL. Offline, stdlib only. One record describes one attempt at one task. Records are closed,
content-free data: identifiers, enums, integers, digests and timestamps, never prose or file paths. A missing
quantity is stated as unknown with a reason; it is never zero. Nothing here observes an agent, runs a check or
authenticates a source: validation is structural and consistency checking of what a recorder declared.
See docs/MEASUREMENT_CONTRACT.md.
"""

import argparse
import csv
import datetime
import hashlib
import io
import json
import re
import sys
import time
from pathlib import Path

from .result_template import _vs  # the verifier's strict JSON loader, digest and exclusive writer

SCHEMA = 'ai-sdlc-measurement/1'
FRAGMENT_SCHEMA = 'ai-sdlc-measurement-fragment/1'
AGGREGATE_SCHEMA = 'ai-sdlc-measurement-aggregate/1'
MAX_RECORDS = 10000
MAX_ITEMS = 5000
MAX_INT = 2 ** 53

IDENT = re.compile(r'[A-Za-z0-9][A-Za-z0-9._+-]{0,95}')
SHA256 = re.compile(r'[0-9a-f]{64}')
REVISION = re.compile(r'[0-9a-f]{40}|[0-9a-f]{64}')
TIMESTAMP = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{1,6})?Z')

CLASSIFICATIONS = ('synthetic', 'public-oss', 'internal', 'private')
CATEGORIES = ('defect-fix', 'feature', 'refactor', 'documentation', 'test', 'security', 'governance', 'release',
              'measurement', 'research', 'maintenance', 'other', 'unknown')
OUTCOMES_EXPECTED = ('integrated-change', 'reviewed-change', 'release', 'report', 'analysis', 'other', 'unknown')
SCOPES = ('single-file', 'multi-file', 'repository', 'cross-repository', 'unknown')
LEVELS = ('low', 'medium', 'high', 'unknown')
COMPLEXITY = ('trivial', 'small', 'medium', 'large', 'unknown')
COMPLEXITY_METHODS = ('operator-judgment', 'agent-judgment', 'unclassified')  # none is calibrated
FAMILIARITY = ('new', 'prior-sessions', 'maintainer', 'unknown')
DEPENDENCIES = ('none', 'present', 'unknown')
PLATFORMS = ('linux', 'macos', 'windows', 'unknown')
SESSIONS = ('fresh', 'persistent', 'unknown')
MODES = ('live', 'replay', 'mock', 'simulated', 'unknown')
BASELINE_STATES = ('clean', 'dirty', 'unknown')
TERMINATIONS = ('completed', 'interrupted', 'abandoned', 'crashed', 'timeout', 'in_progress', 'unknown')
STUDY_KINDS = ('observational', 'exploratory', 'confirmatory')
GOVERNANCE = ('current', 'optimized', 'none', 'unknown')
TOPOLOGY = ('single-agent', 'multi-agent', 'unknown')
EXPERIENCE = ('enabled', 'disabled', 'unknown')
DISPOSITIONS = ('accepted', 'rejected', 'failed', 'interrupted', 'abandoned', 'pending')
TERMINATION_FOR = {
    'accepted': ('completed',), 'rejected': ('completed',), 'failed': ('completed', 'crashed', 'timeout'),
    'interrupted': ('interrupted', 'timeout', 'crashed'), 'abandoned': ('abandoned',),
    'pending': ('completed', 'in_progress', 'unknown'),
}
DECIDERS = ('human', 'independent-evaluator')
EVALUATOR = ('none', 'pending', 'completed', 'unknown')
INTEGRITY = ('verified', 'partial', 'unverified', 'failed')
STAGES = ('baseline', 'final', 'hosted', 'post_integration', 'other')
RESULTS = ('pass', 'partial', 'fail', 'blocked', 'not_run', 'unknown')
INDEPENDENCE = ('none', 'same-actor-family', 'separate-person', 'ci-attested', 'unknown')
CAPTURES = ('concurrent', 'retrospective')
RECORDERS = ('agent', 'operator', 'tool')
COLLECTORS = ('agent', 'operator', 'tool', 'ci', 'independent')
SOURCE_KINDS = ('provider-transcript', 'provider-report', 'billing', 'tool-observed', 'ci-service', 'operator-log',
                'agent-reported', 'derived')
EVIDENCE_CLASSES = ('PUBLIC', 'INTERNAL', 'CONFIDENTIAL', 'RESTRICTED')
PHASES = ('context', 'planning', 'implementation', 'verification', 'governance', 'rework', 'integration',
          'external_wait', 'human_wait')
UNKNOWN_REASONS = ('not_exposed', 'not_recorded', 'not_collected', 'ambiguous', 'withheld')
COVERAGE = ('complete', 'partial')
USAGE_METRICS = ('uncached_input_tokens', 'cache_read_tokens', 'cache_write_tokens', 'output_tokens',
                 'reported_input_total_tokens', 'billed_units', 'model_responses', 'tool_calls', 'subagents',
                 'human_messages', 'corrective_interventions', 'governance_interventions', 'human_active_seconds',
                 'permission_prompts', 'manual_terminal_operations')
OUTCOME_METRICS = ('scope_violations', 'retries', 'recoveries', 'rework_cycles')
METRICS = USAGE_METRICS + OUTCOME_METRICS
INPUT_PARTS = ('uncached_input_tokens', 'cache_read_tokens', 'cache_write_tokens')
COST_BASES = ('billed', 'list_price_estimate')
# Fields that must match before two attempts are treated as comparable. `unknown` in any of them is reported.
GROUP_FIELDS = (
    ('conditions', 'study_id'), ('conditions', 'study_kind'), ('conditions', 'framework'),
    ('conditions', 'governance'), ('conditions', 'topology'), ('conditions', 'experience'),
    ('attempt', 'execution_mode'), ('attempt', 'framework_revision'), ('attempt', 'session'),
    ('attempt', 'provider'), ('attempt', 'agent'), ('attempt', 'agent_version'), ('attempt', 'models'),
    ('attempt', 'platform'), ('attempt', 'configuration_sha256'), ('provenance', 'capture'),
)


class MeasurementError(Exception):
    """A refusal with a stable code. Its detail is a field name, a file name or an attempt identifier."""

    def __init__(self, code, field=None):
        super().__init__(code)
        self.code = code
        self.field = field


def _fail(code, field=None):
    raise MeasurementError(code, field)


# ---------------------------------------------------------------------------------------------
# Structural validators: each takes (value, field) and raises MeasurementError
# ---------------------------------------------------------------------------------------------

def _closed(spec, optional=()):
    def check(value, field):
        if not isinstance(value, dict):
            _fail('schema_invalid', field)
        for key in value:
            if key not in spec:
                _fail('unknown_field', field)
        for key, rule in spec.items():
            if key in value:
                rule(value[key], field + '.' + key)
            elif key not in optional:
                _fail('missing_field', field + '.' + key)
    return check


def _enum(allowed):
    def check(value, field):
        if not isinstance(value, str) or value not in allowed:
            _fail('schema_invalid', field)
    return check


def _match(pattern, *also):
    def check(value, field):
        if not isinstance(value, str) or not (value in also or pattern.fullmatch(value)):
            _fail('schema_invalid', field)
    return check


def _boolean(value, field):
    if not isinstance(value, bool):
        _fail('schema_invalid', field)


def _count(value, field):
    if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= MAX_INT:
        _fail('schema_invalid', field)


def _list(item, unique=False):
    def check(value, field):
        if not isinstance(value, list) or len(value) > MAX_ITEMS:
            _fail('schema_invalid', field)
        for entry in value:
            item(entry, field + '[]')
        if unique and len({json.dumps(entry, sort_keys=True) for entry in value}) != len(value):
            _fail('duplicate_id', field)
    return check


def _nullable(rule):
    def check(value, field):
        if value is not None:
            rule(value, field)
    return check


_ident = _match(IDENT)


def _time(value, field):
    """A UTC timestamp, or the literal `unknown`."""
    if value == 'unknown':
        return
    if not isinstance(value, str) or not TIMESTAMP.fullmatch(value) or _moment(value) is None:
        _fail('invalid_timestamp', field)


def _known_time(value, field):
    if value == 'unknown':
        _fail('invalid_timestamp', field)
    _time(value, field)


def _moment(text):
    try:
        moment = datetime.datetime.strptime(text, '%Y-%m-%dT%H:%M:%S.%fZ' if '.' in text else '%Y-%m-%dT%H:%M:%SZ')
    except ValueError:
        return None
    return moment if 2000 <= moment.year <= 2999 else None


def _ms(start, end):
    delta = _moment(end) - _moment(start)
    return (delta.days * 86400 + delta.seconds) * 1000 + delta.microseconds // 1000


_UNKNOWN = _closed({'unknown': _enum(UNKNOWN_REASONS)})


def _measure(value, field):
    if isinstance(value, dict) and 'unknown' in value:
        _UNKNOWN(value, field)
    else:
        _closed({'value': _count, 'source': _ident, 'coverage': _enum(COVERAGE)})(value, field)


def _cost(value, field):
    if isinstance(value, dict) and 'unknown' in value:
        _UNKNOWN(value, field)
        return
    _closed({'basis': _enum(COST_BASES), 'amount_micro_usd': _count, 'source': _ident, 'coverage': _enum(COVERAGE),
             'price_reference': _ident}, optional=('price_reference',))(value, field)


_SOURCE = _closed({'id': _ident, 'kind': _enum(SOURCE_KINDS), 'convention': _ident,
                   'collected_by': _enum(COLLECTORS), 'evidence': _list(_ident, unique=True)})
_EVIDENCE = _closed({'id': _ident, 'kind': _ident, 'sha256': _match(SHA256, 'unknown'),
                     'classification': _enum(EVIDENCE_CLASSES), 'index_ref': _match(IDENT, 'none')})
_CHECK = _closed({'check_id': _ident, 'stage': _enum(STAGES), 'result': _enum(RESULTS), 'mode': _enum(MODES),
                  'independence': _enum(INDEPENDENCE), 'revision': _match(REVISION, 'unknown'),
                  'evidence': _list(_ident, unique=True)})
_INTERVAL = _closed({'phase': _enum(PHASES), 'started_at': _known_time, 'ended_at': _known_time, 'source': _ident})

_RECORD = _closed({
    'schema': _enum((SCHEMA,)),
    'classification': _enum(CLASSIFICATIONS),
    'task': _closed({
        'task_id': _ident, 'spec_sha256': _match(SHA256, 'unknown'), 'category': _enum(CATEGORIES),
        'expected_outcome': _enum(OUTCOMES_EXPECTED), 'scope': _enum(SCOPES), 'risk': _enum(LEVELS),
        'complexity': _closed({'level': _enum(COMPLEXITY), 'method': _enum(COMPLEXITY_METHODS)}),
        'familiarity': _enum(FAMILIARITY), 'dependencies': _enum(DEPENDENCIES), 'uncertainty': _enum(LEVELS),
        'acceptance_criteria': _list(_ident, unique=True),
    }),
    'attempt': _closed({
        'attempt_id': _ident, 'parent_attempt_id': _nullable(_ident), 'included_in_parent_usage': _boolean,
        'start_revision': _match(REVISION, 'unknown'), 'baseline_state': _enum(BASELINE_STATES),
        'framework_revision': _match(REVISION, 'none', 'unknown'), 'provider': _ident, 'agent': _ident,
        'agent_version': _ident, 'models': _list(_ident, unique=True), 'platform': _enum(PLATFORMS),
        'configuration_sha256': _match(SHA256, 'unknown'), 'session': _enum(SESSIONS), 'session_ref': _ident,
        'execution_mode': _enum(MODES), 'started_at': _time, 'ended_at': _time, 'termination': _enum(TERMINATIONS),
    }),
    'conditions': _closed({
        'study_id': _ident, 'study_kind': _enum(STUDY_KINDS), 'framework': _ident, 'governance': _enum(GOVERNANCE),
        'topology': _enum(TOPOLOGY), 'experience': _enum(EXPERIENCE),
    }),
    'usage': _closed({name: _measure for name in USAGE_METRICS}),
    'cost': _cost,
    'timeline': _list(_INTERVAL, unique=True),
    'outcome': _closed(dict({name: _measure for name in OUTCOME_METRICS}, **{
        'disposition': _enum(DISPOSITIONS),
        'decision': _nullable(_closed({'by': _enum(DECIDERS), 'at': _time, 'revision': _match(REVISION, 'unknown'),
                                       'evidence': _ident})),
        'evaluator': _enum(EVALUATOR), 'evidence_integrity': _enum(INTEGRITY), 'checks': _list(_CHECK),
    })),
    'provenance': _closed({'capture': _enum(CAPTURES), 'recorded_by': _enum(RECORDERS), 'recorded_at': _known_time,
                           'limitations': _list(_ident, unique=True)}),
    'sources': _list(_SOURCE),
    'evidence': _list(_EVIDENCE),
})


def _by_id(entries, field):
    found = {}
    for entry in entries:
        if entry['id'] in found:
            _fail('duplicate_id', field)
        found[entry['id']] = entry
    return found


def validate_record(record):
    """Raise MeasurementError on the first structural or consistency failure."""
    _RECORD(record, 'record')
    attempt, outcome = record['attempt'], record['outcome']
    evidence = _by_id(record['evidence'], 'record.evidence')
    sources = _by_id(record['sources'], 'record.sources')

    # provenance: every source cites evidence, and every reference resolves
    for source in sources.values():
        if not source['evidence']:
            _fail('missing_evidence', 'record.sources')
        if any(ref not in evidence for ref in source['evidence']):
            _fail('unresolved_reference', 'record.sources')
    for check in outcome['checks']:
        if any(ref not in evidence for ref in check['evidence']):
            _fail('unresolved_reference', 'record.outcome.checks')
        if check['result'] in ('pass', 'partial', 'fail', 'blocked') and not check['evidence']:
            _fail('missing_evidence', 'record.outcome.checks')
    keys = [(c['check_id'], c['stage'], c['revision']) for c in outcome['checks']]
    if len(set(keys)) != len(keys):
        _fail('duplicate_id', 'record.outcome.checks')

    values = {}
    for section, names in (('usage', USAGE_METRICS), ('outcome', OUTCOME_METRICS)):
        for name in names:
            measure = record[section][name]
            if 'value' in measure:
                if measure['source'] not in sources:
                    _fail('unresolved_reference', 'record.%s.%s' % (section, name))
                values[name] = measure

    # token accounting: the three input categories are disjoint; a provider total includes all three
    total = values.get('reported_input_total_tokens')
    if total and total['coverage'] == 'complete':
        parts = [values[name] for name in INPUT_PARTS if name in values]
        known = sum(part['value'] for part in parts)
        exact = len(parts) == 3 and all(part['coverage'] == 'complete' for part in parts)
        if known > total['value'] or (exact and known != total['value']):
            _fail('token_accounting', 'record.usage.reported_input_total_tokens')
    responses, output = values.get('model_responses'), values.get('output_tokens')
    if responses and output and (responses['value'] == 0) != (output['value'] == 0):
        _fail('zero_placeholder', 'record.usage.output_tokens')

    cost = record['cost']
    if 'basis' in cost:
        if cost['source'] not in sources:
            _fail('unresolved_reference', 'record.cost.source')
        kind = sources[cost['source']]['kind']
        if cost['basis'] == 'billed':
            if (kind not in ('billing', 'provider-report') or attempt['execution_mode'] != 'live'
                    or 'price_reference' in cost):
                _fail('unsupported_cost', 'record.cost')
        elif kind != 'derived' or cost.get('price_reference') not in evidence:
            _fail('unsupported_cost', 'record.cost')

    # execution mode
    mode = attempt['execution_mode']
    if record['classification'] == 'synthetic' and mode == 'live':
        _fail('mode_conflict', 'record.attempt.execution_mode')
    if mode in ('replay', 'mock', 'simulated') and any(c['mode'] == 'live' for c in outcome['checks']):
        _fail('mode_conflict', 'record.outcome.checks')

    if record['conditions']['study_kind'] != 'observational' and record['conditions']['study_id'] == 'none':
        _fail('schema_invalid', 'record.conditions.study_id')

    # time
    start, end = attempt['started_at'], attempt['ended_at']
    known = start != 'unknown' and end != 'unknown'
    if known and _ms(start, end) < 0:
        _fail('invalid_timestamp', 'record.attempt.ended_at')
    recorded = record['provenance']['recorded_at']
    for name, moment in (('started_at', start), ('ended_at', end)):
        if moment != 'unknown' and _ms(moment, recorded) < -999:  # whole-second recording clocks
            _fail('invalid_timestamp', 'record.attempt.' + name)
    for interval in record['timeline']:
        if interval['source'] not in sources:
            _fail('unresolved_reference', 'record.timeline')
        if _ms(interval['started_at'], interval['ended_at']) < 0:
            _fail('invalid_timestamp', 'record.timeline')
        if ((start != 'unknown' and _ms(start, interval['started_at']) < 0)
                or _ms(interval['ended_at'], recorded if end == 'unknown' else end) < 0):
            _fail('interval_outside_attempt', 'record.timeline')
    decided = record['outcome']['decision']
    if decided and decided['at'] != 'unknown' and (
            _ms(decided['at'], recorded) < -999 or (start != 'unknown' and _ms(start, decided['at']) < 0)):
        _fail('invalid_timestamp', 'record.outcome.decision.at')

    # outcome
    disposition, decision = outcome['disposition'], outcome['decision']
    if attempt['termination'] not in TERMINATION_FOR[disposition]:
        _fail('outcome_conflict', 'record.attempt.termination')
    if attempt['termination'] == 'in_progress' and end != 'unknown':
        _fail('outcome_conflict', 'record.attempt.ended_at')
    if disposition in ('accepted', 'rejected') and decision is None:
        _fail('outcome_conflict', 'record.outcome.decision')
    if disposition == 'pending' and decision is not None:
        _fail('outcome_conflict', 'record.outcome.decision')
    if decision is not None:
        if decision['evidence'] not in evidence:
            _fail('unresolved_reference', 'record.outcome.decision')
        if decision['by'] == 'independent-evaluator' and outcome['evaluator'] != 'completed':
            _fail('outcome_conflict', 'record.outcome.evaluator')
    if outcome['evidence_integrity'] == 'verified' and (
            not evidence or any(item['sha256'] == 'unknown' for item in evidence.values())):
        _fail('integrity_conflict', 'record.outcome.evidence_integrity')

    # delegation
    parent = attempt['parent_attempt_id']
    if parent == attempt['attempt_id'] or (parent is None and attempt['included_in_parent_usage']):
        _fail('delegation_conflict', 'record.attempt')

    # confidentiality: a record meant to be public may only reference public evidence
    if record['classification'] == 'public-oss' and any(
            item['classification'] != 'PUBLIC' for item in evidence.values()):
        _fail('classification_conflict', 'record.classification')


# ---------------------------------------------------------------------------------------------
# Sets of records
# ---------------------------------------------------------------------------------------------

def validate_set(records):
    """Cross-record checks on already valid records. Returns {attempt_id: record}."""
    attempts, tasks, bases = {}, {}, {}
    for record in records:
        attempt, task = record['attempt'], record['task']
        name = attempt['attempt_id']
        if name in attempts:
            _fail('duplicate_record' if attempts[name] == record else 'conflicting_record', name)
        attempts[name] = record
        if tasks.setdefault(task['task_id'], task) != task:
            _fail('task_profile_conflict', name)
        study = record['conditions']
        if study['study_kind'] != 'observational':
            key = (study['study_id'], task['task_id'])
            if bases.setdefault(key, attempt['start_revision']) != attempt['start_revision']:
                _fail('task_baseline_conflict', name)
    for name, record in attempts.items():
        parent = record['attempt']['parent_attempt_id']
        if parent is None:
            continue
        if parent not in attempts:
            _fail('unresolved_parent', name)
        if ((record['classification'] == 'synthetic') != (attempts[parent]['classification'] == 'synthetic')
                or record['attempt']['execution_mode'] != attempts[parent]['attempt']['execution_mode']):
            _fail('mode_conflict', name)
        seen = {name}
        while parent is not None and parent in attempts:
            if parent in seen:
                _fail('delegation_conflict', name)
            seen.add(parent)
            parent = attempts[parent]['attempt']['parent_attempt_id']
    # Two counted attempts of one session with overlapping windows would count the same provider usage twice.
    # An unknown start cannot be shown disjoint; an unknown end is bounded by the recording time (a snapshot).
    sessions = {}
    for name, record in attempts.items():
        attempt = record['attempt']
        if not attempt['included_in_parent_usage'] and attempt['session_ref'] != 'unknown':
            start, end = attempt['started_at'], attempt['ended_at']
            sessions.setdefault(attempt['session_ref'], []).append(
                (datetime.datetime.min if start == 'unknown' else _moment(start),
                 _moment(record['provenance']['recorded_at'] if end == 'unknown' else end), name))
    for windows in sessions.values():
        windows.sort()
        for index, (_start, end, name) in enumerate(windows):
            for later_start, _end, other in windows[index + 1:]:
                if later_start >= end:
                    break
                if not (_related(attempts, name, other) or _related(attempts, other, name)):
                    _fail('overlapping_attempts', other)
    return attempts


def _related(attempts, child, ancestor):
    current = attempts[child]['attempt']['parent_attempt_id']
    while current is not None:
        if current == ancestor:
            return True
        current = attempts[current]['attempt']['parent_attempt_id']
    return False


def _root(attempts, name):
    while attempts[name]['attempt']['parent_attempt_id'] is not None:
        name = attempts[name]['attempt']['parent_attempt_id']
    return name


def _union_ms(spans):
    total, reach = 0, None
    for start, end in sorted((_moment(a), _moment(b)) for a, b in spans):
        if reach is None or start > reach:
            reach = start
        if end > reach:
            delta = end - reach
            total += (delta.days * 86400 + delta.seconds) * 1000 + delta.microseconds // 1000
            reach = end
    return total


def _summary(entries):
    """entries: (value, coverage, convention) or None for unknown. A total exists only when every entry is
    known, complete and counted the same way; different conventions are never added."""
    known = [entry for entry in entries if entry is not None]
    conventions = sorted({entry[2] for entry in known})
    out = {'known': len(known), 'unknown': len(entries) - len(known),
           'partial': sum(entry[1] == 'partial' for entry in known), 'conventions': conventions}
    if not known:
        out['status'] = 'unknown'
    elif len(conventions) > 1:
        out['status'] = 'incompatible_sources'
    elif out['unknown'] or out['partial']:
        out['status'] = 'lower_bound'
        out['known_sum'] = sum(entry[0] for entry in known)
    else:
        out['status'] = 'complete'
        out['total'] = sum(entry[0] for entry in known)
    return out


def _entry(record, measure):
    if 'unknown' in measure:
        return None
    convention = next(s['convention'] for s in record['sources'] if s['id'] == measure['source'])
    return (measure.get('value', measure.get('amount_micro_usd')), measure['coverage'], convention)


def _per_accepted(summary, accepted):
    if not accepted:
        return {'status': 'no_task_accepted'}
    if summary['status'] != 'complete':
        return {'status': 'unknown'}
    return {'status': 'complete', 'numerator': summary['total'], 'denominator': accepted}


def _group(attempts, roots, members):
    records = [attempts[name] for name in roots]
    everyone = [attempts[name] for name in members]
    # Usage and cost that a parent already includes are not counted again. Outcome counts are never dropped.
    counted = [r for r in everyone if not r['attempt']['included_in_parent_usage']]
    dispositions = {value: sum(r['outcome']['disposition'] == value for r in records) for value in DISPOSITIONS}
    accepted = len({r['task']['task_id'] for r in records if r['outcome']['disposition'] == 'accepted'})
    metrics = {name: _summary([_entry(r, r['usage'][name]) for r in counted]) for name in USAGE_METRICS}
    for name in OUTCOME_METRICS:
        metrics[name] = _summary([_entry(r, r['outcome'][name]) for r in everyone])
    cost = {}
    for basis in COST_BASES:
        # billed amounts and list-price estimates are separate quantities and are never added together
        cost[basis] = _summary([_entry(r, r['cost']) if r['cost'].get('basis') == basis else None for r in counted])
    cost['unavailable'] = sum('unknown' in r['cost'] for r in counted)
    elapsed = _summary([
        None if 'unknown' in (r['attempt']['started_at'], r['attempt']['ended_at'])
        else (_ms(r['attempt']['started_at'], r['attempt']['ended_at']), 'complete', 'attempt-window')
        for r in records])
    phases = dict.fromkeys(PHASES, 0)
    covered, timed = 0, 0
    for root in roots:
        spans = [i for name in members if _root(attempts, name) == root for i in attempts[name]['timeline']]
        if not spans:
            continue
        timed += 1
        covered += _union_ms([(i['started_at'], i['ended_at']) for i in spans])
        for phase in PHASES:
            phases[phase] += _union_ms([(i['started_at'], i['ended_at']) for i in spans if i['phase'] == phase])
    per_accepted = {name: _per_accepted(metrics[name], accepted) for name in METRICS}
    for basis in COST_BASES:
        per_accepted[basis + '_micro_usd'] = _per_accepted(cost[basis], accepted)
    per_accepted['elapsed_ms'] = _per_accepted(elapsed, accepted)
    return {
        'attempts': len(roots), 'delegated_records': len(members) - len(roots),
        'tasks': len({r['task']['task_id'] for r in records}), 'accepted_tasks': accepted,
        'dispositions': dispositions, 'provisional': bool(dispositions['pending']),
        'attempts_with_unaccepted_checks': sum(any(c['result'] in ('fail', 'blocked') for c in r['outcome']['checks'])
                                               for r in records),
        'metrics': metrics, 'cost_micro_usd': cost, 'elapsed_ms': elapsed,
        'timeline': {'attempts_with_intervals': timed, 'covered_ms': covered, 'phase_ms': phases,
                     'phases_additive': False},
        'per_accepted_task': per_accepted,
    }


def aggregate(records):
    """Group comparable root attempts. Delegated attempts count toward their root's group."""
    attempts = validate_set(records)
    groups = {}
    for name in sorted(attempts):
        root = attempts[_root(attempts, name)]
        key = {'synthetic': root['classification'] == 'synthetic'}
        key.update({field: root[section][field] for section, field in GROUP_FIELDS})
        key['models'] = sorted(key['models'])
        bucket = groups.setdefault(json.dumps(key, sort_keys=True), (key, [], []))
        bucket[2].append(name)
        if _root(attempts, name) == name:
            bucket[1].append(name)
    result = []
    for _text, (key, roots, members) in sorted(groups.items()):
        unverified = sorted(field for field, value in key.items() if value in ('unknown', []))
        reasons = []
        if key['synthetic']:
            reasons.append('synthetic')
        if key['execution_mode'] != 'live':
            reasons.append('not_live')
        if key['study_kind'] == 'observational':
            reasons.append('observational')
        if any(attempts[name]['provenance']['capture'] != 'concurrent' for name in members):
            reasons.append('retrospective')
        if any(attempts[name]['outcome']['evidence_integrity'] == 'failed' for name in members):
            reasons.append('failed_evidence_integrity')
        if unverified:
            reasons.append('unverified_conditions')
        group = {'key': key, 'comparability': 'unverified' if unverified else 'declared',
                 'unverified_fields': unverified, 'benchmark_eligible': not reasons,
                 'ineligible_reasons': reasons}
        group.update(_group(attempts, roots, members))
        result.append(group)
    return {
        'schema': AGGREGATE_SCHEMA, 'records': len(attempts), 'authenticity': 'not verified',
        'inputs': [{'attempt_id': name, 'sha256': _vs.canonical_digest(attempts[name])} for name in sorted(attempts)],
        'groups': result,
    }


# ---------------------------------------------------------------------------------------------
# Export, creation and import
# ---------------------------------------------------------------------------------------------

def export_csv(records):
    """One row per record. An unknown quantity is the text UNKNOWN, never an empty cell or zero."""
    attempts = validate_set(records)
    plain = (('classification', None), ('task', 'task_id'), ('task', 'category'), ('task', 'complexity'),
             ('task', 'spec_sha256'))
    attempt_fields = ('attempt_id', 'parent_attempt_id', 'included_in_parent_usage', 'start_revision',
                      'baseline_state', 'framework_revision', 'provider', 'agent', 'agent_version', 'models',
                      'platform', 'configuration_sha256', 'session', 'execution_mode', 'started_at', 'ended_at',
                      'termination')
    condition_fields = ('study_id', 'study_kind', 'framework', 'governance', 'topology', 'experience')
    header = ['classification', 'task_id', 'category', 'complexity', 'task_spec_sha256']
    header += list(attempt_fields) + list(condition_fields) + ['capture', 'disposition', 'decided_by', 'evaluator',
                                                              'evidence_integrity', 'checks', 'limitations']
    for name in METRICS:
        header += [name, name + '_coverage', name + '_convention']
    header += ['cost_micro_usd', 'cost_basis', 'cost_coverage', 'record_sha256']
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(header)
    for name in sorted(attempts):
        record = attempts[name]
        row = []
        for section, field in plain:
            value = record[section] if field is None else record[section][field]
            row.append(value['level'] if field == 'complexity' else value)
        for field in attempt_fields:
            value = record['attempt'][field]
            if value is None:
                value = 'none'
            elif isinstance(value, bool):
                value = 'yes' if value else 'no'
            elif isinstance(value, list):
                value = ';'.join(value) or 'UNKNOWN'
            row.append(value)
        row += [record['conditions'][field] for field in condition_fields]
        outcome = record['outcome']
        row += [record['provenance']['capture'], outcome['disposition'],
                outcome['decision']['by'] if outcome['decision'] else 'none', outcome['evaluator'],
                outcome['evidence_integrity'],
                ';'.join('%s:%s:%s' % (c['stage'], c['check_id'], c['result']) for c in outcome['checks']) or 'none',
                ';'.join(record['provenance']['limitations']) or 'none']
        for metric in METRICS:
            entry = _entry(record, record['usage' if metric in USAGE_METRICS else 'outcome'][metric])
            row += list(entry) if entry else ['UNKNOWN', 'UNKNOWN', 'UNKNOWN']
        cost = record['cost']
        row += ([cost['amount_micro_usd'], cost['basis'], cost['coverage']] if 'basis' in cost
                else ['UNKNOWN', 'UNKNOWN', 'UNKNOWN'])
        row.append(_vs.canonical_digest(record))
        writer.writerow(['UNKNOWN' if cell == 'unknown' else cell for cell in row])
    return stream.getvalue()


def new_record(task_id, attempt_id, classification, recorded_at):
    """A valid starting record in which every observable fact is unknown."""
    unknown = {'unknown': 'not_collected'}
    return {
        'schema': SCHEMA, 'classification': classification,
        'task': {'task_id': task_id, 'spec_sha256': 'unknown', 'category': 'unknown', 'expected_outcome': 'unknown',
                 'scope': 'unknown', 'risk': 'unknown', 'complexity': {'level': 'unknown', 'method': 'unclassified'},
                 'familiarity': 'unknown', 'dependencies': 'unknown', 'uncertainty': 'unknown',
                 'acceptance_criteria': []},
        'attempt': {'attempt_id': attempt_id, 'parent_attempt_id': None, 'included_in_parent_usage': False,
                    'start_revision': 'unknown', 'baseline_state': 'unknown', 'framework_revision': 'unknown',
                    'provider': 'unknown', 'agent': 'unknown', 'agent_version': 'unknown', 'models': [],
                    'platform': 'unknown', 'configuration_sha256': 'unknown', 'session': 'unknown',
                    'session_ref': 'unknown', 'execution_mode': 'unknown', 'started_at': 'unknown',
                    'ended_at': 'unknown', 'termination': 'unknown'},
        'conditions': {'study_id': 'none', 'study_kind': 'observational', 'framework': 'unknown',
                       'governance': 'unknown', 'topology': 'unknown', 'experience': 'unknown'},
        'usage': {name: dict(unknown) for name in USAGE_METRICS},
        'cost': dict(unknown),
        'timeline': [],
        'outcome': dict({name: dict(unknown) for name in OUTCOME_METRICS}, disposition='pending', decision=None,
                        evaluator='unknown', evidence_integrity='unverified', checks=[]),
        'provenance': {'capture': 'concurrent', 'recorded_by': 'operator', 'recorded_at': recorded_at,
                       'limitations': []},
        'sources': [], 'evidence': [],
    }


_FRAGMENT_ATTEMPT = ('started_at', 'ended_at', 'models', 'agent_version', 'session_ref', 'provider', 'agent')
_FRAGMENT = _closed({
    'schema': _enum((FRAGMENT_SCHEMA,)), 'recorded_at': _known_time,
    'attempt': _closed({'started_at': _time, 'ended_at': _time, 'models': _list(_ident, unique=True),
                        'agent_version': _ident, 'session_ref': _ident, 'provider': _ident, 'agent': _ident},
                       optional=_FRAGMENT_ATTEMPT),
    'usage': _closed({name: _measure for name in USAGE_METRICS}, optional=USAGE_METRICS),
    'limitations': _list(_ident, unique=True),
    'sources': _list(_SOURCE), 'evidence': _list(_EVIDENCE),
})


def import_fragment(record, fragment):
    """Fill unknown facts of a record from an extractor fragment. A known fact is never overwritten."""
    validate_record(record)
    _FRAGMENT(fragment, 'fragment')
    merged = json.loads(json.dumps(record))
    for field, value in fragment['attempt'].items():
        current = merged['attempt'][field]
        if value in ('unknown', []):
            continue
        if current not in ('unknown', []) and current != value:
            _fail('import_conflict', 'fragment.attempt.' + field)
        merged['attempt'][field] = value
    for name, measure in fragment['usage'].items():
        if 'unknown' in measure:
            continue
        if 'unknown' not in merged['usage'][name]:
            _fail('import_conflict', 'fragment.usage.' + name)
        merged['usage'][name] = measure
    for section in ('sources', 'evidence'):
        merged[section] = merged[section] + fragment[section]  # a repeated id is refused by validation
    provenance = merged['provenance']
    provenance['limitations'] = sorted(set(provenance['limitations']) | set(fragment['limitations']))
    if _ms(provenance['recorded_at'], fragment['recorded_at']) > 0:
        provenance['recorded_at'] = fragment['recorded_at']
    if merged['outcome']['evidence_integrity'] == 'verified' and fragment['evidence']:
        merged['outcome']['evidence_integrity'] = 'partial'  # newly added evidence has not been re-checked
    validate_record(merged)
    return merged


# ---------------------------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------------------------

USAGE = (
    'usage: ai-sdlc measure <command>   EXPERIMENTAL offline measurement records (docs/MEASUREMENT_CONTRACT.md)\n'
    '  new --task-id ID --attempt-id ID --classification synthetic|public-oss|internal|private --out F\n'
    '  import --record F --fragment F --out F\n'
    '  validate RECORD...\n'
    '  aggregate [--out F] RECORD...\n'
    '  export [--out F] RECORD...          CSV, one row per record\n'
)


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise MeasurementError('usage')


def _parser():
    parser = _Parser(prog='ai-sdlc measure', add_help=False, allow_abbrev=False)
    commands = parser.add_subparsers(dest='command', parser_class=_Parser)
    commands.required = True
    new = commands.add_parser('new', add_help=False, allow_abbrev=False)
    for flag in ('--task-id', '--attempt-id', '--classification', '--out'):
        new.add_argument(flag, required=True)
    merge = commands.add_parser('import', add_help=False, allow_abbrev=False)
    for flag in ('--record', '--fragment', '--out'):
        merge.add_argument(flag, required=True)
    for name in ('validate', 'aggregate', 'export'):
        command = commands.add_parser(name, add_help=False, allow_abbrev=False)
        command.add_argument('files', nargs='+')
        if name != 'validate':
            command.add_argument('--out')
    return parser


def load(path):
    try:
        return _vs.load_json(path, 'measurement file')
    except (_vs.Blocked, RecursionError):  # whether deep nesting recurses or fails to parse depends on the host
        _fail('unreadable_file', Path(path).name)


def _load_records(paths):
    if len(paths) > MAX_RECORDS:
        _fail('limit_exceeded', 'files')
    records = []
    for path in paths:
        record = load(path)
        try:
            validate_record(record)
        except MeasurementError as error:
            _fail(error.code, '%s: %s' % (Path(path).name, error.field))
        records.append(record)
    return records


def _write(path, text, records):
    """Create a new file. Output holding non-public records is refused inside a Git work tree."""
    target = Path(path).expanduser().resolve()
    if any(r['classification'] not in ('synthetic', 'public-oss') for r in records) and any(
            (parent / '.git').exists() for parent in target.parents):
        _fail('confidential_output_in_repository', 'out')
    try:
        _vs.write_new(Path(path).expanduser(), text)
    except OSError:
        _fail('output_not_created', 'out')


def _json(value):
    return json.dumps(value, indent=2, sort_keys=True, ensure_ascii=True) + '\n'


def _emit(text, out, records):
    if out is None:
        sys.stdout.write(text)
    else:
        _write(out, text, records)
        sys.stdout.write('measurement output written\n')


def main(argv):
    if list(argv) in ([], ['--help'], ['-h'], ['help']):
        (sys.stdout if argv else sys.stderr).write(USAGE)
        return 0 if argv else 2
    try:
        args = _parser().parse_args(list(argv))
        if args.command == 'new':
            record = new_record(args.task_id, args.attempt_id, args.classification,
                                time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
            validate_record(record)
            _emit(_json(record), args.out, [record])
        elif args.command == 'import':
            merged = import_fragment(load(args.record), load(args.fragment))
            _emit(_json(merged), args.out, [merged])
        else:
            records = _load_records(args.files)
            if args.command == 'validate':
                validate_set(records)
                sys.stdout.write('measurement records ok: records=%d\nauthenticity: not verified '
                                 '(structure and consistency only)\n' % len(records))
            elif args.command == 'aggregate':
                _emit(_json(aggregate(records)), args.out, records)
            else:
                _emit(export_csv(records), args.out, records)
        return 0
    except MeasurementError as error:
        if error.code == 'usage':
            sys.stderr.write('BLOCKED: usage\n' + USAGE)
        else:
            sys.stderr.write('MEASUREMENT-INVALID: %s%s\n' % (error.code, ' (%s)' % error.field if error.field else ''))
        return 2
    except Exception:  # fail closed on anything unexpected; never echo exception text
        sys.stderr.write('MEASUREMENT-INVALID: validation_or_io_failure\n')
        return 2
