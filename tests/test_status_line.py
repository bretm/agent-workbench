"""Status-line opt-in and migrations in disposable homes."""
import base64
import json
import subprocess
import tomllib
import unittest

import test_antigravity
import test_installer as fixtures
from workbench.cli import load_state
from workbench.planner import empty_state, installation
from workbench.transactions import apply


class StatusLineTests(unittest.TestCase):
    setUp = test_antigravity.AntigravityTests.setUp
    tearDown = fixtures.InstallerTests.tearDown
    cli = fixtures.InstallerTests.cli
    repo = fixtures.InstallerTests.repo

    def ok(self, command, *args):
        code, output = self.cli(command, *args)
        self.assertEqual(code, 0, output)
        return output

    def test_opt_in_apply_update_and_scoped_disable(self):
        codex = self.home / '.codex/config.toml'
        codex.parent.mkdir()
        original_toml = 'model = "fixture"\n[tui]\nshow_tooltips = false\n'
        codex.write_text(original_toml)
        claude = self.home / '.claude/settings.json'
        agy = self.home / '.gemini/antigravity-cli/settings.json'

        self.ok('install', '--apply')
        self.assertEqual(codex.read_text(), original_toml)
        self.assertFalse(claude.exists())
        self.assertNotIn('usageIndicators', json.loads(agy.read_text()))
        preview = self.ok('update', '--status-line', '--diff')
        self.assertIn('context-remaining', preview)
        self.assertIn('statusLine', preview)
        self.assertIn('usageIndicators', preview)
        self.assertFalse(claude.exists())

        self.ok('update', '--status-line', '--apply')
        self.ok('check')
        self.assertIn('0 change(s)', self.ok('update'))
        tui = tomllib.loads(codex.read_text())['tui']
        self.assertEqual(tui['status_line'][-1], 'git-branch')
        self.assertTrue(tui['status_line_use_colors'])
        self.assertFalse(tui['show_tooltips'])
        self.assertEqual(json.loads(agy.read_text())['usageIndicators'], ['context', 'quota', 'reset'])

        # Run the command stored by the installer, including a release path with spaces.
        project = self.repo('project fixture')
        subprocess.run(['git', '-C', str(project), 'symbolic-ref', 'HEAD', 'refs/heads/feature/demo'], check=True)
        status = json.loads(claude.read_text())['statusLine']
        data = {
            'model': {'display_name': 'Claude'}, 'effort': {'level': 'high'},
            'workspace': {'current_dir': str(project)},
            'context_window': {'remaining_percentage': 72},
            'rate_limits': {'five_hour': {'used_percentage': 0}, 'seven_day': {'used_percentage': 35}},
        }
        proc = subprocess.run(['/bin/sh', '-c', status['command']], input=json.dumps(data),
                              text=True, capture_output=True, check=True, cwd=self.root, timeout=5)
        self.assertEqual(proc.stdout.strip(), 'Claude (high) | project fixture | '
                         '72% context left | 5h: 0% used | weekly: 35% used | feature/demo')
        sparse = subprocess.run(['/bin/sh', '-c', status['command']], input=json.dumps({
            'model': {'display_name': 'Claude'}, 'context_window': {'remaining_percentage': None},
            'cwd': str(self.root), 'rate_limits': {'spend_limit': {'used_percentage': 80}},
        }), text=True, capture_output=True, check=True, timeout=5)
        self.assertEqual(sparse.stdout.strip(), f'Claude | {self.root.name} | spend: 80% used')
        self.ok('update', '--harness', 'codex', '--no-status-line', '--apply')
        self.assertEqual(codex.read_text(), original_toml)
        self.assertIn('statusLine', json.loads(claude.read_text()))
        self.ok('uninstall', '--apply')
        self.assertFalse(claude.exists())
        self.assertFalse(agy.exists())

    def test_existing_preferences_require_review_and_restore_on_disable(self):
        claude = self.home / '.claude/settings.json'
        claude.parent.mkdir()
        original = {'statusLine': {'type': 'command', 'command': 'printf original'}, 'theme': 'dark'}
        claude.write_text(json.dumps(original))
        code, preview = self.cli('install', '--harness', 'claude', '--status-line', '--apply')
        self.assertEqual(code, 2, preview)
        self.assertIn('--replace-status-line', preview)
        self.assertEqual(json.loads(claude.read_text()), original)
        self.ok('install', '--harness', 'claude', '--replace-status-line', '--apply')
        after = json.loads(claude.read_text())
        after['theme'] = 'light'
        claude.write_text(json.dumps(after))
        self.ok('update', '--no-status-line', '--apply')
        self.assertEqual(json.loads(claude.read_text()), {**original, 'theme': 'light'})
        self.ok('rollback', '--apply')
        self.assertEqual(json.loads(claude.read_text()), after)
        after['statusLine']['command'] = 'printf changed'
        claude.write_text(json.dumps(after))
        for command in ['check', 'uninstall']:
            self.assertEqual(self.cli(command)[0], 2)

    def test_codex_new_tui_table_preserves_preexisting_and_later_settings(self):
        codex = self.home / '.codex/config.toml'
        codex.parent.mkdir()
        original = 'model = "fixture"\n# Keep this comment\n'
        codex.write_text(original)
        self.ok('install', '--harness', 'codex', '--status-line', '--apply')
        with codex.open('a') as stream:
            stream.write('show_tooltips = false\n')
        self.ok('uninstall', '--apply')
        contents = codex.read_text()
        self.assertTrue(contents.startswith(original))
        self.assertEqual(tomllib.loads(contents), {'model': 'fixture', 'tui': {'show_tooltips': False}})

    def test_antigravity_combined_recovery_and_uninstall_preserve_other_settings(self):
        agy = self.home / '.gemini/antigravity-cli/settings.json'
        agy.parent.mkdir(parents=True)
        private = 'unrelated-fixture-token'
        initial = {'settingsToken': private, 'statusLine': {'enabled': False}}
        agy.write_text(json.dumps(initial))
        plan = installation(self.source, self.home, self.state, empty_state(), {'status_line': 'enable'},
                            ['antigravity'], [], {})
        index = next(i for i, op in enumerate(plan.operations, 1) if op['path'] == str(agy))
        with self.assertRaisesRegex(OSError, 'injected transaction failure'):
            apply(plan, self.state, fail_after=index)
        journal = json.loads(next((self.state / 'transactions').glob('*.json')).read_text())
        op = journal['operations'][index - 1]
        self.assertNotIn('before', op)
        self.assertNotIn('after', op)
        self.assertNotIn(private, json.dumps(op))
        self.assertNotIn(base64.b64encode(agy.read_bytes()).decode(), json.dumps(op))

        settings = json.loads(agy.read_text())
        self.assertIn('usageIndicators', settings)
        settings['model'] = 'later'
        agy.write_text(json.dumps(settings))
        self.ok('recover', '--apply')
        expected = {**initial, 'model': 'later'}
        self.assertEqual(json.loads(agy.read_text()), expected)
        self.ok('install', '--harness', 'antigravity', '--status-line', '--apply')
        self.ok('uninstall', '--apply')
        self.assertEqual(json.loads(agy.read_text()), expected)

    def test_release_update_retargets_claude_script(self):
        self.ok('install', '--harness', 'claude', '--status-line', '--apply')
        settings = self.home / '.claude/settings.json'
        first = settings.read_bytes()
        script = self.source / 'runtime/claude-status-line.py'
        script.write_text(script.read_text() + '\n# fixture update\n')
        self.ok('update', '--apply')
        self.assertNotEqual(settings.read_bytes(), first)
        self.ok('check')
        release = self.state / 'releases' / load_state(self.state)['content_hash']
        self.assertEqual((release / 'runtime/claude-status-line.py').read_bytes(), script.read_bytes())
        self.ok('rollback', '--apply')
        self.assertEqual(settings.read_bytes(), first)

    def test_antigravity_custom_line_must_keep_native_quota_row(self):
        settings = self.home / '.gemini/antigravity-cli/settings.json'
        settings.parent.mkdir(parents=True)
        settings.write_text('{"statusLine":{"command":"printf custom"}}')
        code, preview = self.cli('install', '--harness', 'antigravity', '--status-line', '--apply')
        self.assertEqual(code, 2, preview)
        self.assertIn('hides native quota indicators', preview)
