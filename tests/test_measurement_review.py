"""Author-maintained regressions for independent measurement reviews 001 and 002 (B1-B8).

All records and transcripts here are synthetic. Independent reviewer artifacts are held separately.
"""

import contextlib
import io
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_measurement import (DIGEST, T0, T2, T3, Case, at, extractor, m, outside_repository_directory,  # noqa: E402
                              record, value)

PUBLIC = 'PUBLIC'


def line(kind, stamp, session='one', **extra):
    return dict({'type': kind, 'timestamp': stamp, 'sessionId': session, 'version': '9.9.9'}, **extra)


def reply(stamp, ident, output=20, content='text', session='one', **usage):
    counts = {'input_tokens': 2, 'cache_creation_input_tokens': 30, 'cache_read_input_tokens': 4,
              'output_tokens': output}
    counts.update(usage)
    message = {'id': ident, 'model': 'example-model', 'usage': counts}
    if content == 'text':
        message['content'] = [{'type': 'text', 'text': 'x'}]
    elif content is not None:
        message['content'] = content
    return line('assistant', stamp, session, message=message)


def data(*entries):
    return b''.join(json.dumps(entry).encode() + b'\n' for entry in entries)


def extract(blob, **options):
    options.setdefault('recorded_at', T3)
    return extractor.extract(blob, **options)


def imported(attempt_id, fragment):
    base = m.new_record('task-' + attempt_id, attempt_id, 'internal', T3)
    return m.import_fragment(base, fragment)


def live(attempt_id='a1', task_id='task-1', **attempt):
    """A live internal record that is structurally eligible on its own."""
    attempt.setdefault('execution_mode', 'live')
    data_ = record(attempt_id, task_id, **attempt)
    data_['classification'] = 'internal'
    data_['conditions']['study_kind'] = 'confirmatory'
    data_['task']['spec_sha256'] = DIGEST
    return data_


def delegated(parent='a1', included=True, attempt_id='a2', builder=record, **attempt):
    attempt.setdefault('started_at', at(2))
    attempt.setdefault('ended_at', at(4))
    attempt.setdefault('unit_id', 'unknown')
    return builder(attempt_id, disposition='pending', parent_attempt_id=parent, included_in_parent_usage=included,
                   **attempt)


def billed(data_, amount, coverage='complete'):
    data_['cost'] = {'basis': 'billed', 'amount_micro_usd': amount, 'source': 's1', 'coverage': coverage}
    return data_


def refs(data_, *names):
    data_['response_refs'] = list(names)
    return data_


class B1Accounting(Case):
    def test_b1a_a_response_split_by_a_window_boundary_is_refused(self):
        blob = data(reply(at(1), 'r1'), reply(at(3), 'r1'))
        for window in ({'until': at(2)}, {'since': at(2)}):
            with self.assertRaises(extractor.Refused) as caught:
                extract(blob, **window)
            self.assertEqual(str(caught.exception), 'ambiguous_window_split')
        self.assertEqual(extract(blob)['usage']['model_responses']['value'], 1)

    def test_b1b_adjacent_windows_partition_the_responses(self):
        blob = data(reply(at(1), 'r1'), reply(at(2), 'r2'), reply(at(3), 'r3'))
        first, second = extract(blob, until=at(2)), extract(blob, since=at(2))
        self.assertEqual([f['usage']['model_responses']['value'] for f in (first, second)], [1, 2])
        self.assertFalse(set(first['response_refs']) & set(second['response_refs']))
        m.validate_set([imported('a1', first), imported('a2', second)])
        with self.assertRaises(extractor.Refused):
            extract(blob, since=at(2), until=at(2))

    def test_b1c_one_response_in_two_records_is_refused(self):
        copies = [imported(name, extract(data(reply(at(1), 'same', session=session)), final=True))
                  for name, session in (('a1', 'one'), ('a2', 'two'))]
        self.refused('duplicate_response', m.aggregate, copies)
        whole = imported('a1', extract(data(reply(at(1), 'r1'), reply(at(3), 'r2')), final=True))
        part = imported('a2', extract(data(reply(at(3), 'r2')), final=True))
        self.refused('duplicate_response', m.validate_set, [whole, part])

    def test_b1c_a_transcript_window_cannot_back_two_records(self):
        first, second = record('a1'), record('a2', task_id='task-2', started_at=at(20), ended_at=at(25))
        for item in (first, second):
            item['sources'][0]['kind'] = 'provider-transcript'
        self.refused('duplicate_usage_evidence', m.validate_set, [first, second])

    def test_b1c_transcript_usage_without_response_identity_cannot_overlap(self):
        first, second = record('a1'), record('a2', task_id='task-2')
        for index, item in enumerate((first, second)):
            item['sources'][0]['kind'] = 'provider-transcript'
            item['evidence'][0]['sha256'] = str(index) * 64
        self.refused('overlapping_attempts', m.validate_set, [first, second])
        m.validate_set([refs(first, 'r1', 'r2', 'r3', 'r4'), refs(second, 'r5', 'r6', 'r7', 'r8')])

    def test_b1d_related_overlap_needs_an_explicit_boundary(self):
        parent = record('a1', session_ref='shared')
        child = delegated(included=False, session_ref='shared')
        self.refused('overlapping_attempts', m.aggregate, [parent, child])
        refs(parent, 'p1', 'p2', 'p3', 'p4')
        refs(child, 'c1', 'c2', 'c3')  # fewer references than counted responses is not a boundary
        self.refused('overlapping_attempts', m.aggregate, [parent, child])
        refs(child, 'c1', 'c2', 'c3', 'c4')
        self.assertEqual(self.only_group([parent, child])['metrics']['output_tokens']['total'], 400)
        refs(child, 'p1', 'c2', 'c3', 'c4')
        self.refused('duplicate_response', m.aggregate, [parent, child])
        child['attempt']['included_in_parent_usage'] = True
        self.refused('inclusion_conflict', m.aggregate, [parent, child])  # the parent does not list c2 to c4
        refs(child, 'p1', 'p2', 'p3', 'p4')  # now the parent states that it holds each of them once
        self.assertEqual(self.only_group([parent, child])['metrics']['output_tokens']['total'], 200)

    def test_b1d_unknown_sessions_cannot_separate_overlapping_records(self):
        pair = [record('a1', session_ref='unknown'), record('a2', task_id='task-2', session_ref='unknown')]
        self.refused('overlapping_attempts', m.validate_set, pair)

    def test_b1e_a_complete_inclusive_parent_cannot_be_below_its_children(self):
        for coverage in ('complete', 'partial'):
            child = delegated()
            child['usage']['output_tokens'] = value(500, coverage=coverage)
            self.refused('inclusion_conflict', m.validate_set, [record(), child])
        siblings = [delegated(attempt_id=name) for name in ('a2', 'a3')]
        for item in siblings:
            item['usage']['output_tokens'] = value(150)
        self.refused('inclusion_conflict', m.validate_set, [record()] + siblings)  # 300 inside 200
        nested = [delegated(), delegated(parent='a2', attempt_id='a3', started_at=at(2), ended_at=at(3))]
        nested[0]['usage']['output_tokens'] = {'unknown': 'not_exposed'}
        nested[1]['usage']['output_tokens'] = value(201)
        self.refused('inclusion_conflict', m.validate_set, [record()] + nested)

    def test_b1e_a_partial_parent_is_raised_to_its_children(self):
        parent, child = record(), delegated()
        parent['usage']['output_tokens'] = value(0, coverage='partial')
        summary = self.only_group([parent, child])['metrics']['output_tokens']
        self.assertEqual((summary['status'], summary['known_sum']), ('lower_bound', 200))
        child['sources'][0]['convention'] = 'another.v1'
        self.assertEqual(self.only_group([parent, child])['metrics']['output_tokens']['status'],
                         'incompatible_sources')

    def test_b1e_a_mixed_convention_grandchild_cannot_hide_an_excessive_child(self):
        child, grandchild = delegated(), delegated(parent='a2', attempt_id='a3', started_at=at(2), ended_at=at(3))
        child['usage']['output_tokens'] = value(500, coverage='partial')
        grandchild['sources'][0]['convention'] = 'another.v1'
        self.refused('inclusion_conflict', m.validate_set, [record(), child, grandchild])

    def test_b1e_a_complete_response_list_holds_the_included_responses(self):
        parent, child = refs(record(), 'p1', 'p2', 'p3', 'p4'), refs(delegated(), 'c1')
        self.refused('inclusion_conflict', m.validate_set, [parent, child])
        m.validate_set([parent, refs(delegated(), 'p4')])
        parent['usage']['model_responses'] = value(4, coverage='partial')  # a partial list may omit them
        m.validate_set([parent, child])

    def test_included_siblings_cannot_duplicate_an_observation(self):
        parent = record()
        parent['usage']['output_tokens'] = {'unknown': 'not_recorded'}
        siblings = [delegated(attempt_id=name, session_ref='shared') for name in ('a2', 'a3')]
        for child in siblings:
            child['sources'][0]['kind'] = 'provider-transcript'
        self.refused('duplicate_usage_evidence', m.aggregate, [parent] + siblings)
        siblings[1]['evidence'][0]['sha256'] = 'd' * 64
        self.refused('overlapping_attempts', m.aggregate, [parent] + siblings)

    def test_exact_response_list_includes_indirect_descendants(self):
        parent = refs(record(), 'one', 'two', 'three', 'four')
        child = delegated()
        grandchild = delegated(parent='a2', attempt_id='a3', started_at=at(2), ended_at=at(3))
        grandchild['response_refs'] = ['different']
        grandchild['usage']['model_responses'] = value(1)
        self.refused('inclusion_conflict', m.validate_set, [grandchild, child, parent])
        grandchild['response_refs'] = ['two']
        m.validate_set([grandchild, child, parent])

    def test_exact_count_covers_distinct_included_identities_without_root_list(self):
        parent, child = record(), refs(delegated(), 'x')
        grand = refs(delegated(parent='a2', attempt_id='a3', started_at=at(2), ended_at=at(3)), 'y')
        for item in (child, grand):
            item['usage']['model_responses'] = value(1, coverage='partial')
        parent['usage']['model_responses'] = value(1)
        self.refused('inclusion_conflict', m.validate_set, [grand, parent, child])
        parent['usage']['model_responses'] = value(2)
        m.validate_set([parent, child, grand])

    def test_open_sibling_window_includes_its_full_recording_tick(self):
        parent = record()
        start = '2026-01-01T00:02:00'
        first = delegated(session_ref='shared', started_at=T0, ended_at='unknown', termination='in_progress')
        first['provenance']['recorded_at'] = start + 'Z'
        second = delegated(attempt_id='a3', session_ref='shared', started_at=start + '.2Z', ended_at=start + '.5Z')
        self.refused('overlapping_attempts', m.validate_set, [parent, first, second])

    def test_complete_parent_and_incompatible_included_convention(self):
        parent, child = record(), delegated()
        child['sources'][0]['convention'] = 'other.v1'
        group = self.only_group([parent, child])
        metric = group['metrics']['output_tokens']
        self.assertEqual(metric['status'], 'incompatible_sources')
        self.assertNotIn('total', metric)
        self.assertEqual(group['per_accepted_unit']['output_tokens'], {'status': 'unknown'})

    def test_b1f_known_delegated_cost_is_never_suppressed(self):
        parent = live()
        child = billed(delegated(builder=live), 9)
        group = self.only_group([parent, child])
        cost = group['cost_micro_usd']
        self.assertEqual((cost['billed']['status'], cost['billed']['known_sum'], cost['unavailable']),
                         ('lower_bound', 9, 0))
        billed(parent, 8)
        self.refused('inclusion_conflict', m.aggregate, [parent, child])
        billed(parent, 9)
        self.assertEqual(self.only_group([parent, child])['cost_micro_usd']['billed']['total'], 9)


class B2Telemetry(Case):
    def refuse(self, reason, blob, **options):
        with self.assertRaises(extractor.Refused) as caught:
            extract(blob, **options)
        self.assertEqual(str(caught.exception), reason)

    def test_b2a_duplicate_fields_are_refused(self):
        good = data(reply(at(1), 'r'))
        for old, new in ((b'"output_tokens": 20', b'"output_tokens": 900, "output_tokens": 20'),
                         (b'"type": "assistant"', b'"type": "user", "type": "assistant"')):
            self.refuse('duplicate_field', good.replace(old, new))
        self.refuse('malformed_transcript', good.replace(b'"output_tokens": 20', b'"output_tokens": NaN'))

    def test_b2b_contradictions_are_refused(self):
        self.refuse('contradictory_usage', data(reply(at(1), 'r', 5), reply(at(2), 'r', 9)))
        for breakdown in ({'ephemeral_5m_input_tokens': 1, 'ephemeral_1h_input_tokens': 1},
                          {'ephemeral_1h_input_tokens': 31}, {'ephemeral_1h_input_tokens': -1}):
            self.refuse('contradictory_usage', data(reply(at(1), 'r', cache_creation=breakdown)))
        other_model = reply(at(2), 'r')
        other_model['message']['model'] = 'another-model'
        self.refuse('contradictory_usage', data(reply(at(1), 'r'), other_model))
        two_ids = reply(at(1), 'r')
        two_ids['session_id'] = 'two'
        self.refuse('contradictory_session', data(two_ids))
        noticed = reply(at(1), 'r')
        noticed['message']['model'] = '<synthetic>'
        self.refuse('contradictory_usage', data(noticed))
        calls = [[{'type': 'tool_use', 'id': 't', 'name': name}] for name in ('Bash', 'Agent')]
        self.refuse('contradictory_tool_call',
                    data(reply(at(1), 'r', content=calls[0]), reply(at(2), 'r', content=calls[1])))

    def test_b2c_missing_structure_is_not_zero(self):
        usage = extract(data(reply(at(1), 'r', content=None)), final=True)['usage']
        for name in ('tool_calls', 'subagents'):
            self.assertEqual(usage[name], {'unknown': 'not_recorded'})
        call = [{'type': 'tool_use', 'id': 't', 'name': 'Bash'}]
        for second in (None, 'text-not-a-list', ['x'], [{'type': 'server_tool_use'}], [{'type': 'novel'}]):
            fragment = extract(data(reply(at(1), 'r1', content=call), reply(at(2), 'r2', content=second)))
            self.assertEqual((fragment['usage']['tool_calls']['value'], fragment['usage']['tool_calls']['coverage']),
                             (1, 'partial'))
            self.assertIn('tool-structure-incomplete', fragment['limitations'])
        fragment = extract(data(reply(at(1), 'r', server_tool_use={'web_search_requests': 1})))
        self.assertIn('tool-structure-incomplete', fragment['limitations'])

    def test_b2d_tool_calls_need_an_identifier_and_a_name(self):
        for block in ({'type': 'tool_use'}, {'type': 'tool_use', 'id': 't'}, {'type': 'tool_use', 'name': 'Bash'},
                      {'type': 'tool_use', 'id': '', 'name': 'Bash'}, {'type': 'tool_use', 'id': 1, 'name': 'Bash'}):
            self.refuse('invalid_tool_call', data(reply(at(1), 'r', content=[block])))

    def test_b2e_a_final_window_does_not_make_telemetry_complete(self):
        fragment = extract(data(reply(at(1), 'r')), final=True)
        self.assertEqual({item['coverage'] for item in fragment['usage'].values()}, {'partial'})
        self.assertEqual(fragment['attempt']['ended_at'], at(1))
        self.assertIn('completeness-not-established', fragment['limitations'])


class B3Arithmetic(Case):
    def parts(self, total, coverage, part_coverage='complete'):
        item = record()
        item['usage']['reported_input_total_tokens'] = value(total, coverage=coverage)
        item['usage']['cache_write_tokens'] = value(50, coverage=part_coverage)
        return item

    def test_b3a_exact_values_and_lower_bounds_must_agree_both_ways(self):
        self.invalid('token_accounting', self.parts(2000, 'partial'))  # lower bound above the exact sum
        self.invalid('token_accounting', self.parts(1049, 'complete', 'partial'))  # exact total below bounds
        m.validate_record(self.parts(1050, 'partial'))
        m.validate_record(self.parts(1, 'partial'))
        m.validate_record(self.parts(2000, 'partial', 'partial'))
        m.validate_record(self.parts(2000, 'complete', 'partial'))

    def test_b3b_a_partial_zero_is_not_an_upper_bound(self):
        for name in ('model_responses', 'output_tokens'):
            item = record()
            item['usage'][name] = value(0, coverage='partial')
            m.validate_record(item)
            item['usage'][name] = value(0)
            self.invalid('zero_placeholder', item)

    def test_b3c_an_unstated_convention_gives_no_number(self):
        for convention in ('unknown', 'UNKNOWN', 'unspecified', 'none'):
            item = record()
            item['sources'][0]['convention'] = convention
            group = self.only_group([item])
            summary = group['metrics']['output_tokens']
            self.assertEqual(summary['status'], 'unknown_convention')
            self.assertFalse({'total', 'known_sum'} & set(summary))
            self.assertEqual(group['per_accepted_unit']['output_tokens'], {'status': 'unknown'})

    def test_responses_listed_must_match_a_complete_count(self):
        self.invalid('response_accounting', refs(record(), 'r1'))


class B4Comparability(Case):
    def test_b4a_baseline_states_never_pool_and_study_tasks_share_one(self):
        pair = [record('a1'), record('a2', task_id='task-2', baseline_state='dirty')]
        self.assertEqual(len(m.aggregate(pair)['groups']), 2)
        self.refused('task_baseline_conflict', m.validate_set,
                     [record('a1'), record('a2', baseline_state='dirty')])

    def test_b4b_eligibility_needs_specification_revision_and_baseline(self):
        self.assertTrue(self.only_group([live()])['structurally_eligible'])
        for section, field, reason in (('task', 'spec_sha256', 'unknown_specification'),
                                       ('attempt', 'start_revision', 'unknown_start_revision'),
                                       ('attempt', 'baseline_state', 'unknown_baseline_state')):
            item = live()
            item[section][field] = 'unknown'
            group = self.only_group([item])
            self.assertFalse(group['structurally_eligible'])
            self.assertIn(reason, group['ineligible_reasons'])

    def test_b4c_delegated_records_must_share_study_and_arm(self):
        for field, other in (('study_kind', 'observational'), ('study_id', 'other-study'), ('framework', 'native'),
                             ('governance', 'optimized'), ('experience', 'enabled')):
            child = delegated(builder=live)
            child['conditions'][field] = other
            with self.assertRaises(m.MeasurementError) as caught:
                m.aggregate([live(), child])
            self.assertIn(caught.exception.code, ('delegation_conflict', 'study_conflict'))
        self.refused('delegation_conflict', m.validate_set,
                     [live(), delegated(builder=live, framework_revision='d' * 40)])
        self.refused('delegation_conflict', m.validate_set, [live(), delegated(builder=live, task_id='other')])
        second = live('a9', task_id='task-2')
        second['conditions']['study_kind'] = 'exploratory'
        self.refused('study_conflict', m.validate_set, [live(), second])

    def test_b4c_every_contributing_record_counts_for_eligibility(self):
        for field, other, reason in (('start_revision', 'unknown', 'unknown_start_revision'),
                                     ('provider', 'unknown', 'unverified_delegated_conditions'),
                                     ('ended_at', 'unknown', 'unverified_delegated_conditions')):
            child = delegated(builder=live, **{field: other})
            if field == 'ended_at':
                child['attempt']['termination'] = 'in_progress'
                child['attempt']['ended_at'] = 'unknown'
                parent = live(ended_at='unknown', termination='in_progress', disposition='pending')
                child['outcome']['disposition'] = 'pending'
            else:
                parent = live()
            self.assertIn(reason, self.only_group([parent, child])['ineligible_reasons'])
        families = []
        for index, model in enumerate(('model-x', 'model-y')):
            name = 'p%d' % index
            families += [live(name, task_id='task-%d' % index),
                         delegated(name, builder=live, attempt_id='c%d' % index, task_id='task-%d' % index,
                                   models=[model])]
        for item in families:
            item['conditions']['topology'] = 'multi-agent'
        group = self.only_group(families)
        self.assertEqual(group['ineligible_reasons'], ['mixed_delegated_conditions'])
        self.assertEqual(len(group['delegated_profiles']), 2)

    def test_single_agent_arm_discloses_delegation_conflict(self):
        parent, child = live(), delegated(builder=live)
        self.assertTrue(self.only_group([parent])['structurally_eligible'])
        for records in ([parent, child], [parent]):
            if len(records) == 1:
                parent['usage']['subagents'] = value(1, coverage='partial')
            group = self.only_group(records)
            self.assertFalse(group['structurally_eligible'])
            self.assertIn('topology_conflict', group['ineligible_reasons'])

    def test_b4d_concurrent_capture_must_be_declared(self):
        self.assertEqual(m.new_record('t', 'a', 'internal', T3)['provenance']['capture'], 'unknown')
        item = live()
        item['provenance']['capture'] = 'unknown'
        self.assertIn('capture_not_declared', self.only_group([item])['ineligible_reasons'])

    def test_structural_eligibility_is_not_qualification(self):
        group = self.only_group([live()])
        self.assertEqual(group['scientific_qualification'], 'not_assessed')
        self.assertNotIn('benchmark_eligible', group)


class B5Units(Case):
    def run_of(self, name, unit, disposition='accepted', task='task-1', minute=0, **attempt):
        return record(name, task, disposition, unit_id=unit, started_at=at(minute), ended_at=at(minute + 1),
                      **attempt)

    def test_b5_repetitions_retries_tasks_and_specifications_are_separate(self):
        records = [self.run_of('a1', 'u1', 'failed', termination='crashed'), self.run_of('a2', 'u1', minute=2),
                   self.run_of('a3', 'u2', minute=4), self.run_of('a4', 'u3', 'rejected', minute=6),
                   self.run_of('a5', 'u4', task='task-2', minute=8)]
        records[4]['task']['spec_sha256'] = DIGEST
        group = self.only_group(records)
        self.assertEqual((group['attempts'], group['distinct_tasks'], group['accepted_distinct_tasks']), (5, 2, 2))
        self.assertEqual(group['experimental_units'],
                         {'status': 'complete', 'count': 4, 'accepted': 3, 'retry_attempts': 1})
        self.assertEqual(group['distinct_task_specifications'], {'known': 1, 'tasks_without_specification': 1})
        self.assertEqual(group['per_accepted_unit']['output_tokens'],
                         {'status': 'complete', 'numerator': 1000, 'denominator': 3})
        self.assertEqual(group['per_accepted_distinct_task']['output_tokens'],
                         {'status': 'complete', 'numerator': 1000, 'denominator': 2})
        self.assertFalse({'per_accepted_task', 'tasks', 'accepted_tasks'} & set(group))

    def test_b5_two_acceptances_of_one_unit_count_once(self):
        group = self.only_group([self.run_of('a1', 'u1'), self.run_of('a2', 'u1', minute=2)])
        self.assertEqual(group['experimental_units']['accepted'], 1)

    def test_b5_unstated_units_and_nothing_accepted(self):
        group = self.only_group([self.run_of('a1', 'unknown'), self.run_of('a2', 'u1', minute=2)])
        self.assertEqual(group['experimental_units'], {'status': 'unknown', 'attempts_without_unit': 1})
        self.assertEqual(group['per_accepted_unit']['output_tokens'], {'status': 'unknown_units'})
        self.assertIn('unknown_experimental_unit', group['ineligible_reasons'])
        group = self.only_group([self.run_of('a1', 'u1', 'failed')])
        self.assertEqual(group['per_accepted_unit']['output_tokens'], {'status': 'no_unit_accepted'})
        self.assertEqual(group['per_accepted_distinct_task']['output_tokens'], {'status': 'no_task_accepted'})

    def test_b5_a_unit_is_one_task_under_one_arm(self):
        first = self.run_of('a1', 'u1')
        self.refused('unit_conflict', m.validate_set, [first, self.run_of('a2', 'u1', task='task-2', minute=2)])
        other_arm = self.run_of('a2', 'u1', minute=2)
        other_arm['conditions']['framework'] = 'native'
        self.refused('unit_conflict', m.validate_set, [first, other_arm])
        self.refused('delegation_conflict', m.validate_set, [record(), delegated(unit_id='another-unit')])


class B6Timeline(Case):
    def interval(self, start, end, phase='context'):
        return {'phase': phase, 'started_at': start, 'ended_at': end, 'source': 's1'}

    def test_b6a_microseconds_are_summed_before_conversion(self):
        records = []
        for index in range(3):
            item = record('a%d' % index, started_at=at(index), ended_at='2026-01-01T00:%02d:00.000900Z' % index)
            item['timeline'] = [self.interval(item['attempt']['started_at'], item['attempt']['ended_at'])]
            records.append(item)
        group = self.only_group(records)
        closed = group['timeline']['closed_attempts']
        self.assertEqual((closed['covered_ms'], closed['phase_ms']['context'], group['elapsed_ms']['total']),
                         (2, 2, 2))
        one = record()
        one['timeline'] = [self.interval('2026-01-01T00:01:%02d.000000Z' % i, '2026-01-01T00:01:%02d.000900Z' % i)
                           for i in range(3)]
        self.assertEqual(self.only_group([one])['timeline']['closed_attempts']['covered_ms'], 2)

    def test_b6b_delegated_time_stays_inside_every_ancestor(self):
        for window in ({'started_at': at(11), 'ended_at': at(25)}, {'started_at': at(9), 'ended_at': at(11)}):
            self.refused('delegation_window', m.validate_set, [record(), delegated(**window)])
        late_parent = record(started_at=at(3))
        self.refused('delegation_window', m.validate_set, [late_parent, delegated()])
        child = delegated(started_at='unknown', ended_at='unknown')
        child['timeline'] = [self.interval(at(9), at(12), 'implementation')]
        self.refused('delegation_window', m.validate_set, [record(), child])
        grandchild = delegated(parent='a2', attempt_id='a3', started_at=at(5), ended_at=at(6))
        self.refused('delegation_window', m.validate_set, [record(), delegated(), grandchild])

    def test_recording_clock_precision_bounds_attempts_and_decisions(self):
        item = record(disposition='pending', started_at=T0, ended_at=T0)
        clock = '2026-01-01T00:00:01'
        item['provenance']['recorded_at'] = clock + '.100Z'
        for suffix in ('.100999Z', '.101000Z', '.900Z'):
            item['attempt']['ended_at'] = clock + suffix
            if suffix == '.100999Z':
                m.validate_record(item)
            else:
                self.invalid('invalid_timestamp', item)
        item['provenance']['recorded_at'] = clock + 'Z'
        m.validate_record(item)
        accepted = record()
        accepted['provenance']['recorded_at'] = T2[:-1] + '.000000Z'
        accepted['outcome']['decision']['at'] = T2[:-1] + '.000001Z'
        self.invalid('invalid_timestamp', accepted)

    def test_b6_open_attempts_are_not_compared_with_elapsed_time(self):
        item = record(disposition='pending', ended_at='unknown', termination='in_progress')
        item['timeline'] = [self.interval(at(1), at(2))]
        timeline = self.only_group([item])['timeline']
        self.assertEqual(timeline['closed_attempts']['covered_ms'], 0)
        self.assertEqual(timeline['open_attempts']['covered_ms'], 60000)
        self.assertFalse(timeline['phases_additive'])


class B7Confidentiality(Case):
    def setUp(self):
        self.base = outside_repository_directory(self)

    def run_main(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = m.main([str(a) for a in args])
        return code, out.getvalue(), err.getvalue()

    def save(self, name, item):
        path = self.base / name
        path.write_text(json.dumps(item))
        return path

    def test_b7a_confidential_fragments_cannot_enter_public_or_synthetic_records(self):
        fragment = extract(data(reply(at(1), 'r')), final=True)
        for classification in ('synthetic', 'public-oss'):
            base = m.new_record('t', 'a', classification, T3)
            self.refused('classification_conflict', m.import_fragment, base, fragment)
        merged = m.import_fragment(m.new_record('t', 'a', 'internal', T3), fragment)
        self.assertEqual(merged['evidence'][0]['classification'], 'CONFIDENTIAL')
        bare = dict(fragment, evidence=[], sources=[], usage={})
        self.refused('missing_evidence', m.import_fragment, m.new_record('t', 'a', 'synthetic', T3), bare)
        borrowed = json.loads(json.dumps(fragment))
        borrowed['sources'][0]['evidence'] = ['e1']
        self.refused('unresolved_reference', m.import_fragment, record(), borrowed)
        item = record()
        item['evidence'][0]['classification'] = 'INTERNAL'
        self.invalid('classification_conflict', item)

    def test_b7a_a_genuinely_public_synthetic_fragment_is_accepted(self):
        fragment = extract(data(reply(at(1), 'r')), final=True)
        fragment['evidence'][0]['classification'] = PUBLIC
        base = m.new_record('t', 'a', 'synthetic', T3)
        base['attempt']['execution_mode'] = 'simulated'
        self.assertEqual(m.import_fragment(base, fragment)['classification'], 'synthetic')

    def test_b7b_one_digest_has_one_classification(self):
        internal = record('a2', 'task-2', session_ref='other')
        internal['classification'] = 'internal'
        internal['evidence'][0]['classification'] = 'CONFIDENTIAL'
        for command in (m.validate_set, m.aggregate, m.export_csv):
            self.refused('classification_conflict', command, [record(), internal])
        twice = json.loads(json.dumps(internal))
        twice['evidence'].append(dict(twice['evidence'][0], id='e2', classification=PUBLIC))
        self.invalid('classification_conflict', twice)

    def test_b7_outputs_carry_the_most_restrictive_classification(self):
        internal = record('a2', 'task-2')
        internal['classification'] = 'internal'
        internal['evidence'][0].update(classification='RESTRICTED', sha256='c' * 64)
        out = m.aggregate([record(), internal])
        self.assertEqual((out['classification'], out['evidence_classification']), ('internal', 'RESTRICTED'))
        group = out['groups'][0]
        self.assertEqual((group['classification'], group['evidence_classification']), ('internal', 'RESTRICTED'))
        self.assertIn(',RESTRICTED,', m.export_csv([internal]))

    def test_b7c_diagnostics_name_positions_only(self):
        broken = self.base / 'secret-client-name.json'
        broken.write_text('{')
        invalid = record('secret-attempt')
        invalid['task']['task_id'] = 'secret value'
        cases = (('validate', broken), ('validate', self.save('secret-file.json', invalid)),
                 ('validate', *[self.save('x.json', record('secret-attempt'))] * 2),
                 ('import', '--record', broken, '--fragment', broken, '--out', self.base / 'o'),
                 ('export', '--out', self.base / 'x.json', self.base / 'x.json'))
        for args in cases:
            code, out, err = self.run_main(*args)
            self.assertEqual((code, out), (2, ''), args[0])
            self.assertNotIn('secret', err)
            self.assertNotIn(str(self.base), err)
        self.assertIn('input 2', self.run_main(*cases[2])[2])
        with contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit):
            extractor.main(['--secret-flag', 'secret-path'])
        self.assertEqual(err.getvalue(), 'EXTRACT-REFUSED: usage\n')

    def test_b7d_restricted_output_needs_a_destination_outside_any_repository(self):
        internal = record()
        internal['classification'] = 'internal'
        path = self.save('i.json', internal)
        for command in ('aggregate', 'export'):
            code, out, err = self.run_main(command, path)
            self.assertEqual((code, out), (2, ''))
            self.assertIn('confidential_output_requires_file', err)
        work, bare = self.base / 'work', self.base / 'bare'
        (work / '.git' / 'info').mkdir(parents=True)
        for name in ('objects', 'refs'):
            (bare / name).mkdir(parents=True)
        (bare / 'HEAD').write_text('ref: refs/heads/main\n')
        for target in (work / 'o', work / '.git' / 'o', work / '.git' / 'info' / 'o', bare / 'refs' / 'o'):
            code, _, err = self.run_main('export', '--out', target, path)
            self.assertEqual(code, 2)
            self.assertIn('confidential_output_in_repository', err)
            self.assertFalse(target.exists())
        self.assertEqual(self.run_main('export', '--out', self.base / 'ok.csv', path)[0], 0)
        public = self.save('s.json', record())
        self.assertEqual(self.run_main('aggregate', public)[0], 0)
        self.assertEqual(self.run_main('export', '--out', work / 'public.csv', public)[0], 0)


class B8ImportProvenance(Case):
    def test_known_quantity_needs_a_fragment_local_source(self):
        fragment = extract(data(reply(at(1), 'r')), final=True)
        fragment.update(attempt={}, sources=[], usage={'tool_calls': value(30)})
        base = record()
        base['classification'] = 'internal'
        self.refused('unresolved_reference', m.import_fragment, base, fragment)
        self.assertIn('unknown', base['usage']['tool_calls'])


if __name__ == '__main__':
    unittest.main()
