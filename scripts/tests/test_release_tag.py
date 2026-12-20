"""Tag-triggered iOS release (CheL-175): tag parsing, the version/CHANGELOG checks, the
`resolve` CLI, and the contract of release-ios.yml and the Fastfile. Stdlib-only."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/ci'))

import release_tag  # noqa: E402

WORKFLOW = ROOT / '.github' / 'workflows' / 'release-ios.yml'
FASTFILE = ROOT / 'fastlane' / 'Fastfile'

CHANGELOG = '''# Changelog

---

## [Unreleased]

## [1.2.3] — 2026-12-01

### Release notes
- You can now do a thing.

### Changes
- #1: Do a thing (PR #2) [user] MINOR
'''


class ParseTagTests(unittest.TestCase):
    def test_release_tag_gives_its_version(self):
        self.assertEqual(release_tag.parse_tag('v1.2.3'), ('1.2.3', False))

    def test_dry_run_tag_gives_its_base_version(self):
        self.assertEqual(release_tag.parse_tag('v1.2.3-dryrun.1'), ('1.2.3', True))

    def test_multi_digit_parts_are_accepted(self):
        self.assertEqual(release_tag.parse_tag('v10.20.30-dryrun.12'), ('10.20.30', True))

    def test_tag_without_the_v_prefix_is_rejected(self):
        with self.assertRaises(release_tag.ReleaseTagError):
            release_tag.parse_tag('1.2.3')

    def test_two_part_version_is_rejected(self):
        with self.assertRaises(release_tag.ReleaseTagError):
            release_tag.parse_tag('v1.2')

    def test_pre_release_suffix_other_than_dryrun_is_rejected(self):
        with self.assertRaises(release_tag.ReleaseTagError):
            release_tag.parse_tag('v1.2.3-rc.1')

    def test_dry_run_without_a_counter_is_rejected(self):
        with self.assertRaises(release_tag.ReleaseTagError):
            release_tag.parse_tag('v1.2.3-dryrun')

    def test_leading_zero_in_a_part_is_rejected(self):
        with self.assertRaises(release_tag.ReleaseTagError):
            release_tag.parse_tag('v01.2.3')

    def test_branch_name_is_rejected(self):
        with self.assertRaises(release_tag.ReleaseTagError):
            release_tag.parse_tag('main')

    def test_empty_ref_is_rejected(self):
        with self.assertRaises(release_tag.ReleaseTagError):
            release_tag.parse_tag('')


class CheckReleaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.changelog = Path(self.tmp.name) / 'CHANGELOG.md'
        self.changelog.write_text(CHANGELOG)

    def test_matching_version_with_a_heading_passes(self):
        release_tag.check_release('1.2.3', json.dumps({'version': '1.2.3'}), self.changelog)

    def test_version_different_from_package_json_is_rejected(self):
        with self.assertRaisesRegex(release_tag.ReleaseTagError, 'package.json'):
            release_tag.check_release('1.2.4', json.dumps({'version': '1.2.3'}), self.changelog)

    def test_missing_changelog_heading_is_rejected(self):
        with self.assertRaisesRegex(release_tag.ReleaseTagError, 'CHANGELOG'):
            release_tag.check_release('1.2.4', json.dumps({'version': '1.2.4'}), self.changelog)

    def test_unreadable_package_json_is_rejected(self):
        with self.assertRaisesRegex(release_tag.ReleaseTagError, 'package.json'):
            release_tag.check_release('1.2.3', 'not json', self.changelog)


class RequireOnMainTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        self.git('init', '-q', '-b', 'main')
        self.git('config', 'user.email', 'test@example.com')
        self.git('config', 'user.name', 'Test')
        self.git('commit', '-q', '--allow-empty', '-m', 'first')

    def git(self, *args):
        subprocess.run(['git', *args], cwd=self.repo, check=True, capture_output=True)

    def test_commit_on_the_main_ref_passes(self):
        self.git('update-ref', 'refs/remotes/origin/main', 'HEAD')
        release_tag.require_on_main(self.repo)

    def test_commit_ahead_of_the_main_ref_is_rejected(self):
        self.git('update-ref', 'refs/remotes/origin/main', 'HEAD')
        self.git('commit', '-q', '--allow-empty', '-m', 'second')
        with self.assertRaisesRegex(release_tag.ReleaseTagError, 'not on main'):
            release_tag.require_on_main(self.repo)

    def test_missing_main_ref_is_rejected_with_a_reason(self):
        with self.assertRaisesRegex(release_tag.ReleaseTagError, 'compare'):
            release_tag.require_on_main(self.repo)


class MainCliTests(unittest.TestCase):
    """End-to-end: main() in a temporary repo layout, as the `resolve` job invokes it."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        (self.repo / 'docs').mkdir()
        (self.repo / 'docs/CHANGELOG.md').write_text(CHANGELOG)
        (self.repo / 'package.json').write_text(json.dumps({'version': '1.2.3'}))
        self.git('init', '-q', '-b', 'main')
        self.git('config', 'user.email', 'test@example.com')
        self.git('config', 'user.name', 'Test')
        self.git('add', '.')
        self.git('commit', '-q', '-m', 'release commit')
        self.git('update-ref', 'refs/remotes/origin/main', 'HEAD')

    def git(self, *args):
        subprocess.run(['git', *args], cwd=self.repo, check=True, capture_output=True)

    def commit_off_main(self):
        self.git('checkout', '-q', '-b', 'feature')
        (self.repo / 'extra.txt').write_text('x')
        self.git('add', '.')
        self.git('commit', '-q', '-m', 'unreviewed commit')

    def run_main(self, ref_name, ref_type='tag'):
        output = self.repo / 'github_output.txt'
        env = dict(os.environ, GITHUB_OUTPUT=str(output), GITHUB_REF_NAME=ref_name, GITHUB_REF_TYPE=ref_type)
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/ci/release_tag.py')],
                                cwd=self.repo, env=env, text=True, capture_output=True)
        outputs = {}
        if output.exists():
            for line in output.read_text().splitlines():
                key, _, value = line.partition('=')
                outputs[key] = value
        return result, outputs

    def test_release_tag_writes_version_and_no_dry_run(self):
        result, outputs = self.run_main('v1.2.3')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(outputs, {'version': '1.2.3', 'dry_run': 'false'})

    def test_dry_run_tag_writes_dry_run_true(self):
        result, outputs = self.run_main('v1.2.3-dryrun.1')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(outputs, {'version': '1.2.3', 'dry_run': 'true'})

    def test_release_tag_on_a_commit_outside_main_fails_with_a_reason(self):
        self.commit_off_main()
        result, outputs = self.run_main('v1.2.3')
        self.assertEqual(result.returncode, 1)
        self.assertIn('not on main', result.stderr)
        self.assertEqual(outputs, {})

    def test_dry_run_tag_on_a_commit_outside_main_still_passes(self):
        self.commit_off_main()
        result, outputs = self.run_main('v1.2.3-dryrun.1')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(outputs, {'version': '1.2.3', 'dry_run': 'true'})

    def test_dry_run_outside_main_reports_it_as_a_notice(self):
        self.commit_off_main()
        result, _ = self.run_main('v1.2.3-dryrun.1')
        self.assertIn('::notice::dry run: the tagged commit is not on main', result.stdout)

    def test_dry_run_on_main_reports_no_notice(self):
        result, _ = self.run_main('v1.2.3-dryrun.1')
        self.assertNotIn('::notice::', result.stdout)

    def test_branch_ref_fails_without_outputs(self):
        result, outputs = self.run_main('main', ref_type='branch')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(outputs, {})

    def test_version_mismatch_fails_with_a_reason(self):
        result, outputs = self.run_main('v9.9.9-dryrun.1')
        self.assertEqual(result.returncode, 1)
        self.assertIn('package.json', result.stderr)
        self.assertEqual(outputs, {})

    def test_malformed_tag_fails_with_a_reason(self):
        result, _ = self.run_main('v1.2')
        self.assertEqual(result.returncode, 1)
        self.assertIn('release tag', result.stderr)


class WorkflowContractTests(unittest.TestCase):
    def setUp(self):
        self.text = WORKFLOW.read_text()

    def push_block(self):
        match = re.search(r'(?ms)^  push:\n(.*?)^  \S', self.text)
        self.assertIsNotNone(match, 'no push trigger')
        return match.group(1)

    def test_resolve_checks_out_full_history_to_compare_with_main(self):
        resolve = self.text.split('  testflight:')[0]
        self.assertRegex(resolve, r'(?m)^\s+fetch-depth: 0$')

    def test_push_trigger_is_v_tags(self):
        self.assertRegex(self.push_block(), r"tags:\s*\[\s*['\"]?v\*['\"]?\s*\]")

    def test_push_trigger_does_not_run_on_branches(self):
        self.assertNotRegex(self.push_block(), r'branches:')

    def test_manual_dispatch_stays(self):
        self.assertRegex(self.text, r'(?m)^  workflow_dispatch:')

    def test_gate_job_and_script_are_gone(self):
        self.assertNotIn('release_gate', self.text)
        self.assertNotRegex(self.text, r'(?m)^  gate:')

    def test_resolve_job_runs_release_tag_script(self):
        self.assertRegex(self.text, r'(?m)^  resolve:')
        self.assertIn('python3 scripts/ci/release_tag.py', self.text)

    def test_testflight_waits_for_resolve(self):
        self.assertRegex(self.text, r'(?m)^    needs: resolve$')

    def test_testflight_skips_dry_runs(self):
        self.assertIn("needs.resolve.outputs.dry_run != 'true'", self.text)

    def test_version_comes_from_resolve(self):
        self.assertIn('version:"${{ needs.resolve.outputs.version }}"', self.text)

    def test_build_number_is_still_the_run_number(self):
        self.assertIn('build:"${{ github.run_number }}"', self.text)

    def test_release_job_keeps_the_testflight_environment(self):
        self.assertRegex(self.text, r'(?m)^    environment: testflight$')


class FastfileContractTests(unittest.TestCase):
    def setUp(self):
        self.text = FASTFILE.read_text()

    def test_notes_come_from_the_changelog_tool(self):
        self.assertIn('scripts/changelog/changelog.py', self.text)
        self.assertIn('notes', self.text)

    def test_release_gate_is_not_referenced(self):
        self.assertNotIn('release_gate', self.text)

    def test_notes_are_read_before_the_archive_is_built(self):
        self.assertLess(self.text.index('testflight_changelog(options[:version])'), self.text.index('gym('))


if __name__ == '__main__':
    unittest.main()
