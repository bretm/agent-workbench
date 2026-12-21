"""Quiet-prompts preferences on fresh and existing disposable installations."""
import json
import tomllib
import unittest

import test_antigravity
import test_installer as fixtures
from workbench.planner import empty_state, installation
from workbench.transactions import apply


class QuietPromptsTests(unittest.TestCase):
    setUp = test_antigravity.AntigravityTests.setUp
    tearDown = fixtures.InstallerTests.tearDown
    cli = fixtures.InstallerTests.cli

    def ok(self, command, *args):
        code, output = self.cli(command, *args)
        self.assertEqual(code, 0, output)
        return output

    def test_opt_in_on_update_restores_only_changed_settings(self):
        self.ok('install', '--apply')
        codex = self.home / '.codex/config.toml'
        claude = self.home / '.claude/settings.json'
        agy = self.home / '.gemini/antigravity-cli/settings.json'
        initial_toml = 'model = "fixture"\n[tui]\n"show_tooltips"=true # keep this comment\nrecap_2026_seen = true\n'
        codex.write_text(initial_toml)
        claude.write_text('{"env": {"OTHER": "private-fixture-value"}, "spinnerTipsEnabled": true}')
        before_agy = json.loads(agy.read_text())
        self.assertNotIn('showTips', before_agy)

        preview = self.ok('update', '--quiet-prompts', '--diff')
        for key in ('show_tooltips', 'spinnerTipsEnabled', 'CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY', 'showFeedbackSurvey'):
            self.assertIn(key, preview)
        self.assertNotIn('private-fixture-value', preview)
        self.assertEqual(codex.read_text(), initial_toml)
        self.ok('update', '--quiet-prompts', '--apply')
        self.assertIn('"show_tooltips"=false # keep this comment', codex.read_text())
        self.assertFalse(json.loads(claude.read_text())['spinnerTipsEnabled'])
        self.assertEqual(json.loads(claude.read_text())['env']['CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY'], '1')
        self.assertFalse(json.loads(agy.read_text())['showFeedbackSurvey'])
        self.assertFalse(json.loads(agy.read_text())['showTips'])
        self.ok('check')
        self.assertIn('0 change(s)', self.ok('update'))

        for path in [self.state / 'state.json', *(self.state / 'transactions').glob('*.json')]:
            self.assertNotIn('private-fixture-value', path.read_text())
        claude.write_text(json.dumps({**json.loads(claude.read_text()), 'theme': 'light'}))
        self.ok('update', '--harness', 'claude', '--no-quiet-prompts', '--apply')
        self.assertEqual(json.loads(claude.read_text()), {
            'env': {'OTHER': 'private-fixture-value'}, 'spinnerTipsEnabled': True, 'theme': 'light',
        })
        self.assertFalse(tomllib.loads(codex.read_text())['tui']['show_tooltips'])
        self.ok('uninstall', '--apply')
        self.assertEqual(codex.read_text(), initial_toml)
        self.assertFalse(agy.exists())

    def test_recovery_preserves_changes_outside_owned_keys(self):
        claude = self.home / '.claude/settings.json'
        plan = installation(self.source, self.home, self.state, empty_state(), {'quiet_prompts': True},
                            ['claude'], [], {})
        index = next(i for i, op in enumerate(plan.operations, 1) if op['path'] == str(claude))
        with self.assertRaisesRegex(OSError, 'injected transaction failure'):
            apply(plan, self.state, fail_after=index)
        settings = json.loads(claude.read_text())
        settings['env']['LATER'] = 'keep'
        claude.write_text(json.dumps(settings))
        self.ok('recover', '--apply')
        self.assertEqual(json.loads(claude.read_text()), {'env': {'LATER': 'keep'}})

    def test_combines_with_status_line_and_permission_grants(self):
        codex = self.home / '.codex/config.toml'
        claude = self.home / '.claude/settings.json'
        agy = self.home / '.gemini/antigravity-cli/settings.json'
        self.ok('install', '--quiet-prompts', '--apply')
        self.assertEqual(tomllib.loads(codex.read_text())['tui'], {
            'recap_2026_seen': True, 'show_tooltips': False,
        })
        self.ok('update', '--status-line', '--apply')
        self.ok('update', '--no-quiet-prompts', '--apply')
        self.assertIn('status_line', tomllib.loads(codex.read_text())['tui'])
        self.assertNotIn('env', json.loads(claude.read_text()))
        self.assertIn('permissions', json.loads(agy.read_text()))
        self.ok('rollback', '--apply')
        self.assertTrue(tomllib.loads(codex.read_text())['tui']['recap_2026_seen'])
        self.ok('uninstall', '--apply')
        for path in (codex, claude, agy):
            self.assertFalse(path.exists(), path)

    def test_existing_matching_keys_stay_user_owned_and_owned_drift_blocks(self):
        agy = self.home / '.gemini/antigravity-cli/settings.json'
        agy.parent.mkdir(parents=True)
        agy.write_text('{"showTips":false}')
        self.ok('install', '--harness', 'antigravity', '--quiet-prompts', '--apply')
        settings = json.loads(agy.read_text())
        settings['showTips'] = True
        agy.write_text(json.dumps(settings))
        self.ok('check')
        settings['showFeedbackSurvey'] = 0
        agy.write_text(json.dumps(settings))
        code, output = self.cli('update')
        self.assertEqual(code, 2, output)
        self.assertIn('locally modified managed quiet-prompts setting', output)
        settings['showFeedbackSurvey'] = False
        agy.write_text(json.dumps(settings))
        self.ok('uninstall', '--apply')
        self.assertEqual(json.loads(agy.read_text()), {'showTips': True})
