"""Static handoff compatibility checks; these do not prove agent compliance."""

import importlib.util
from pathlib import Path
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('delivery_installer', ROOT / 'scripts/install_skill.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class DeliveryReportingTests(unittest.TestCase):
    def test_default_reporting_and_explicit_acceptance_remain_distinct(self):
        workflow = (ROOT / 'WORKFLOW.md').read_text()
        result = (ROOT / installer.RESULT_TEMPLATE).read_text()
        for text in (workflow, result):
            self.assertIn('without an interactive acceptance prompt', text)
            self.assertIn('requested by the owner or required by project policy for high-risk delivery', text)
        self.assertIn('human acceptance PENDING', workflow)
        self.assertIn('**Decision:** PENDING', result)
        self.assertIn('only from an explicit human decision', result)
        self.assertIn('Acceptance does not authorize push', result)
        self.assertIn('One initial human plan approval covers all in-scope micro-slices', workflow)

    def test_prompt_and_interval_attribution_require_observation(self):
        for name in ('WORKFLOW.md', 'RESULT.md'):
            text = installer.reference_bytes(name).decode()
            self.assertIn('active execution', text)
            self.assertIn('human waiting', text)
            self.assertIn('native CLI permission prompts separately from BOV plan-approval prompts', text)
            self.assertIn('UNKNOWN', text)
        self.assertIn('complete observed window', (ROOT / 'WORKFLOW.md').read_text())
        for name in ('WORKFLOW.md', 'RESULT.md'):
            text = installer.reference_bytes(name).decode()
            self.assertIn('complete operator-maintained count or CLI trace', text)
            self.assertIn('UNKNOWN', text)

    def test_offline_handoff_and_pending_templates(self):
        self.assertIn(b'WORKFLOW.md', installer.payload()['SKILL.md'])
        self.assertIn(b'without an interactive acceptance prompt', installer.reference_bytes('WORKFLOW.md'))
        self.assertIn(b'**Decision:** PENDING', installer.reference_bytes('RESULT.md'))

    def test_mutable_report_is_never_read_or_packaged(self):
        original = Path.read_bytes
        def guarded(path):
            if path == ROOT / 'RESULT.md':
                raise AssertionError('mutable report read during packaging')
            return original(path)
        with mock.patch.object(Path, 'read_bytes', guarded):
            first = installer.payload()
            self.assertEqual(first, installer.payload())
        expected = (ROOT / installer.RESULT_TEMPLATE).read_bytes().replace(b'](../README.md', b'](README.md')
        self.assertNotIn('framework/RESULT.md', first)
        self.assertEqual(installer.reference_bytes('RESULT.md'), expected)

    def test_missing_template_fails_without_report_fallback(self):
        with mock.patch.object(installer, 'RESULT_TEMPLATE', Path('templates/missing-result.md')):
            with self.assertRaises(installer.Blocked):
                installer.reference_bytes('RESULT.md')

    def test_root_report_can_be_absent_without_affecting_bundle(self):
        original = Path.is_file
        def guarded(path):
            if path == ROOT / 'RESULT.md':
                return False
            return original(path)
        expected = installer.payload()
        with mock.patch.object(Path, 'is_file', guarded):
            self.assertEqual(installer.payload(), expected)


if __name__ == '__main__':
    unittest.main()
