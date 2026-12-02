"""Every scenario of the verification-correctness study must produce its expected verdict."""

import importlib.util
import unittest
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location('verification_study', Path(__file__).with_name('verification_study.py'))
study = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(study)


class VerificationStudyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = study.run_study()

    def test_every_scenario_matches_its_expected_verdict(self):
        rows = self.rows
        self.assertEqual({r['group'] for r in rows}, {s['group'] for s in study.SCENARIOS})
        for row in rows:
            with self.subTest(scenario=row['scenario']):
                self.assertEqual((row['actual'], row['actual_codes']), (row['expected'], row['expected_codes']))

    def test_pass_always_rests_on_an_operator_record_and_never_on_declared_non_live_output(self):
        for row in self.rows:
            if row['group'] not in ('baseline', 'commits', 'mode', 'evidence'):
                continue
            report = row['report'] or {}
            if report.get('status') != 'PASS':
                continue
            with self.subTest(scenario=row['scenario']):
                self.assertTrue(report['trust']['baseline'].startswith('operator-supplied record'))
                self.assertLessEqual({e['execution_mode'] for e in report['evidence']}, {'live', 'unknown'})
                self.assertEqual({e['execution'] for e in report['evidence']}, {'not-verified'})

    def test_detail_lists_are_bounded_while_every_file_is_judged(self):
        rows = {r['scenario']: r for r in self.rows if r['group'] == 'unapproved'}
        reasons = rows['500 new unapproved ignored files']['report']['failure_reasons']
        listed = [r['detail'] for r in reasons if r['code'] == 'ignored_path_unapproved']
        self.assertEqual(len(listed), 51)
        self.assertEqual(listed[-1], '450 further new ignored files')


if __name__ == '__main__':
    unittest.main()
