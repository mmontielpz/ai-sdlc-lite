"""Negative controls for tests/run.py: every way of losing or hiding a result must fail the run."""
import io
import pathlib
import sys
import tempfile
import textwrap
import unittest

import run as runner

PASSING = '''
    import unittest
    class T(unittest.TestCase):
        def test_ok(self):
            pass
'''


class RunnerControls(unittest.TestCase):
    def suite(self, modules, expected=(), skips=(), exact=False, only=None):
        with tempfile.TemporaryDirectory() as tmp:
            for name, body in modules.items():
                (pathlib.Path(tmp) / (name + '.py')).write_text(textwrap.dedent(body), encoding='utf-8')
            out = io.StringIO()
            try:
                problems = runner.run_suite(tmp, 2, expected, skips, exact, only, out)
            finally:
                # Discovery imports into this process; leave nothing behind for the next control.
                for name in [n for n in sys.modules if n.startswith('test_ctl_')]:
                    del sys.modules[name]
                while tmp in sys.path:
                    sys.path.remove(tmp)
        return problems, out.getvalue()

    def case(self, name, body):
        """A one-test module with a unique name, so discovery in this process never reuses another control."""
        return {name: 'import os, unittest\nclass T(unittest.TestCase):\n' + textwrap.indent(textwrap.dedent(body), '    ')}

    def assertProblem(self, needle, problems):
        self.assertTrue(any(needle in p for p in problems), problems)

    def test_passing_modules_report_exact_counts(self):
        problems, out = self.suite({'test_ctl_a': PASSING, 'test_ctl_b': PASSING}, expected=('test_ctl_a',))
        self.assertEqual(problems, [])
        self.assertIn('Discovered=2 Run=2 Skipped=0 Modules=2', out)
        self.assertIn('NOTICE: modules not in expected_modules (consider adding): test_ctl_b', out)

    def test_injected_failure_fails(self):
        problems, out = self.suite(self.case('test_ctl_fail', 'def test_bad(self):\n    self.fail("injected")\n'))
        self.assertProblem('failures, errors or unexpected successes: test_ctl_fail', problems)
        self.assertIn('injected', out)

    def test_missing_expected_module_fails(self):
        problems, _ = self.suite({'test_ctl_present': PASSING}, expected=('test_ctl_absent',))
        self.assertProblem('Expected test modules contributing no tests: test_ctl_absent', problems)

    def test_empty_module_fails(self):
        problems, _ = self.suite({'test_ctl_full': PASSING, 'test_ctl_empty': 'x = 1\n'})
        self.assertProblem('Test modules on disk contributing no tests: test_ctl_empty', problems)

    def test_no_tests_fails(self):
        problems, _ = self.suite({})
        self.assertProblem('No tests discovered', problems)

    def test_import_error_fails(self):
        problems, _ = self.suite({'test_ctl_import': 'import kuwaken_no_such_module\n'})
        self.assertTrue(problems)

    def test_crashed_worker_fails_even_with_exit_zero(self):
        for code in (0, 3):
            problems, _ = self.suite(self.case('test_ctl_crash%d' % code, 'def test_exit(self):\n    os._exit(%d)\n' % code))
            self.assertProblem('worker produced no report', problems)
            self.assertProblem('ran 0 of 1 discovered tests', problems)

    def test_unexpected_skip_fails_and_expected_skip_is_exact_in_ci(self):
        module = self.case('test_ctl_skip', '@unittest.skip("why")\ndef test_s(self):\n    pass\n')
        identity = 'test_ctl_skip.T.test_s'
        self.assertProblem('unexpected skip set', self.suite(module)[0])
        self.assertEqual(self.suite(module, skips=(identity,), exact=True)[0], [])
        passing = self.case('test_ctl_skip2', 'def test_s(self):\n    pass\n')
        missing = ('test_ctl_skip2.T.test_s',)
        self.assertEqual(self.suite(passing, skips=missing)[0], [])
        self.assertProblem('unexpected skip set', self.suite(passing, skips=missing, exact=True)[0])

    def test_expected_failure_fails(self):
        module = self.case('test_ctl_xfail', '@unittest.expectedFailure\ndef test_x(self):\n    self.fail()\n')
        self.assertProblem('expected failures are not allowed', self.suite(module)[0])

    def test_tests_that_never_start_fail(self):
        module = {'test_ctl_stop': '''
            import unittest
            class T(unittest.TestCase):
                @classmethod
                def setUpClass(cls):
                    raise unittest.SkipTest('whole class')
                def test_a(self):
                    pass
        '''}
        self.assertProblem('never started', self.suite(module)[0])

    def test_unknown_selection_fails(self):
        problems, _ = self.suite({'test_ctl_only': PASSING}, only=['test_ctl_typo'])
        self.assertProblem('Unknown test modules: test_ctl_typo', problems)

    def test_policy_covers_every_module_on_disk(self):
        here = {p.stem for p in pathlib.Path(__file__).parent.glob('test_*.py')}
        self.assertEqual(here, set(runner.EXPECTED_MODULES))
        self.assertLessEqual(set(runner.INVARIANTS), here)

    def test_ci_runs_the_full_policy(self):
        workflow = (pathlib.Path(__file__).parents[1] / '.github/workflows/ci.yml').read_text(encoding='utf-8')
        self.assertEqual(workflow.count('run: python -B tests/run.py --ci --jobs 4\n'), 2)


if __name__ == '__main__':
    unittest.main()
