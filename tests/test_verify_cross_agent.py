"""Independent contract and Git regression cases for the correctness review."""
import contextlib
import io
import json
from unittest import mock

from test_verify_scope import Fixture, run, vs


class CrossAgentChecks(Fixture):
    def check(self, data, *flags, record=None):
        result = self.meta / 'result.json'
        result.write_text(json.dumps(data))
        baseline = record or self.operator_record(data)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = vs.main(['verify', '--repo', str(self.repo), '--result', str(result),
                            '--baseline-record', str(baseline), *flags])
        report = json.loads(output.getvalue())
        self.assertEqual(code, vs.EXIT[report['status']])
        return report

    def test_optional_fields_validate_present_values(self):
        for field, value, location in [
            ('execution', None, 'check'), ('sha256', None, 'check'),
            ('execution_state', None, 'top'), ('failure_reasons', 'ok', 'top'),
            ('execution', {'mode': 'live', 'producer': []}, 'check'),
            ('execution', {'mode': 'live', 'run_id': False}, 'check'),
            ('execution', {'mode': 'live', 'tree': None}, 'check'),
        ]:
            with self.subTest(field=field, value=value):
                data = self.contract(modified_paths=[])
                target = data if location == 'top' else data['verification'][0]
                target[field] = value
                report = self.check(data)
                self.assertEqual(report['status'], 'BLOCKED')
                if field == 'execution':
                    self.assertIn('provenance_invalid', self.codes(report))

    def test_scope_and_live_declaration_policy(self):
        for mode, normal, strict in [(None, 'PASS', 'PARTIAL'), ('unknown', 'PASS', 'PARTIAL'),
                                     ('live', 'PASS', 'PASS'), ('replay', 'PARTIAL', 'PARTIAL'),
                                     ('mock', 'PARTIAL', 'PARTIAL'), ('simulated', 'PARTIAL', 'PARTIAL')]:
            data = self.contract(modified_paths=[])
            if mode is not None:
                data['verification'][0]['execution'] = {'mode': mode}
            with self.subTest(mode=mode):
                self.assertEqual(self.check(data)['status'], normal)
                report = self.check(data, '--require-live')
                self.assertEqual(report['status'], strict)
                self.assertEqual(report['evidence'][0]['execution'], 'not-verified')

    def test_literal_git_names_under_recursive_rules(self):
        names = ['src/red blue.txt', 'src/naïve/日本.txt', 'src/e\u0301/n\next.txt', 'src/d\nir/note.txt']
        for name in names:
            self.write(name, 'fixture')
        allowed = self.contract(modified_paths=names)
        self.assertEqual(self.check(allowed)['status'], 'PASS')
        for glob in ('src/**', '**/*.txt'):
            with self.subTest(glob=glob):
                report = self.check(dict(allowed, protected_paths=[glob]))
                self.assertEqual(report['status'], 'BLOCKED')
                self.assertEqual({r['detail'] for r in report['failure_reasons']
                                  if r['code'] == 'protected_path_modified'}, set(names))

    def test_merge_resolution_is_classified_after_subsequent_merge(self):
        branch = run(self.repo, 'branch', '--show-current')
        for topic, content in [('first', 'edition two\n'), ('second', 'a\n')]:
            run(self.repo, 'checkout', '-qb', topic)
            run(self.repo, 'commit', '-q', '--allow-empty', '-m', topic)
            run(self.repo, 'checkout', '-q', branch)
            run(self.repo, 'merge', '--no-ff', '--no-commit', topic)
            self.write('docs/a.md', content)
            run(self.repo, 'commit', '-qam', 'merge edition')
        self.assertEqual(run(self.repo, 'diff', '--name-only', self.base, 'HEAD'), '')
        data = self.contract(modified_paths=[], allowed_paths=['docs/**'])
        self.assertEqual(self.check(data)['status'], 'PASS')
        report = self.check(dict(data, protected_paths=['docs/**']))
        self.assertIn('protected_path_modified', self.codes(report))
        self.assertEqual(report['status'], 'BLOCKED')

    def test_historical_modes_require_sensitive_approval(self):
        path = self.repo / 'src/app.py'
        for mode in (0o755, 0o644):
            path.chmod(mode)
            run(self.repo, 'commit', '-qam', 'change script mode')
        data = self.contract(modified_paths=[])
        report = self.check(data)
        self.assertIn('special_file_change', self.codes(report))
        self.assertEqual(self.check(dict(data, allowed_sensitive_paths=['src/**']))['status'], 'PASS')

    def test_reason_limits_apply_to_tracked_paths(self):
        names = [f'docs/p{i:02}.txt' for i in range(54)]
        for name in names:
            self.write(name, 'fixture')
        run(self.repo, 'add', 'docs')
        report = self.check(self.contract(modified_paths=names))
        self.assertEqual(report['status'], 'BLOCKED')
        self.assertEqual(report['modified_paths'], names)
        self.assertEqual(report['failure_details_omitted'], {'out_of_scope_modification': 4})
        details = [r for r in report['failure_reasons'] if r['code'] == 'out_of_scope_modification']
        self.assertEqual(len(details), 51)

    def test_oversized_dirty_file_is_not_proved_preserved(self):
        self.write('docs/a.md', 'already changed')
        with mock.patch.object(vs, 'MAX_EVIDENCE', 8):
            record = vs.make_baseline(self.repo)
            saved = self.meta / 'baseline.json'
            saved.write_text(json.dumps(record))
            self.write('docs/a.md', 'changed a second time')
            data = self.contract(modified_paths=['docs/a.md'], baseline_dirty_paths=['docs/a.md'])
            self.assertIn('out_of_scope_modification', self.codes(self.check(data, record=saved)))

    def test_historical_link_type_is_retained(self):
        path = self.repo / 'src/reference'
        path.symlink_to('app.py')
        run(self.repo, 'add', 'src/reference')
        run(self.repo, 'commit', '-qm', 'reference')
        run(self.repo, 'rm', 'src/reference')
        run(self.repo, 'commit', '-qm', 'remove reference')
        self.assertIn('special_file_change', self.codes(self.check(self.contract(modified_paths=[]))))

    def test_unavailable_history_fails_closed(self):
        run(self.repo, 'commit', '-q', '--allow-empty', '-m', 'next')
        # Exercise the public shallow-repository indicator without relying on transport or modifying Git metadata.
        real_git = vs.git

        def shallow(root, *args):
            if args == ('rev-parse', '--is-shallow-repository'):
                return 0, b'true\n'
            return real_git(root, *args)

        with mock.patch.object(vs, 'git', side_effect=shallow):
            report = self.check(self.contract(modified_paths=[]))
        self.assertEqual(report['status'], 'BLOCKED')
        self.assertIn('verification_error', self.codes(report))

    def test_git_budget_exhaustion_never_uses_partial_output(self):
        with mock.patch.object(vs, 'MAX_GIT_OUTPUT', 5):
            with self.assertRaises(vs.Blocked):
                vs.git(self.repo, 'rev-parse', 'HEAD')
        with mock.patch.object(vs, 'MAX_GIT_FIELDS', 1):
            self.assertIn('verification_error', self.codes(self.check(self.contract(modified_paths=[]))))

    def test_truncated_ignored_prefix_detects_provable_addition(self):
        self.write('.gitignore', 'build/\n')
        run(self.repo, 'add', '.gitignore')
        run(self.repo, 'commit', '-qm', 'build directory')
        self.base = run(self.repo, 'rev-parse', 'HEAD')
        self.write('build/m', 'fixture')
        self.write('build/z', 'fixture')
        with mock.patch.object(vs, 'IGNORED_CAP', 1):
            record = vs.make_baseline(self.repo)
        saved = self.meta / 'baseline.json'
        saved.write_text(json.dumps(record))
        self.write('build/a', 'fixture')
        data = self.contract(modified_paths=[], ignorable_paths=['build/**'], protected_paths=['build/a'])
        report = self.check(data, record=saved)
        self.assertEqual(report['status'], 'BLOCKED')
        self.assertIn('protected_path_modified', self.codes(report))
        self.assertIn('ignored_listing_truncated', self.codes(report))

    def test_duplicate_nested_fields_are_ambiguous(self):
        result = self.meta / 'duplicate.json'
        result.write_text('{"verification":[{"execution":{"mode":"unknown","mode":"unknown"}}]}')
        with self.assertRaisesRegex(vs.Blocked, 'duplicate field'):
            vs.load_json(result, 'result contract')
