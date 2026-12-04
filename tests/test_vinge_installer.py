"""Entry ownership, redacted transactions and recovery with disposable clients."""
import base64
import json
import tomllib
import unittest

import test_installer as fixtures
from workbench.cli import load_state
from workbench.planner import empty_state, installation
from workbench.transactions import apply


class VingeInstallerTests(unittest.TestCase):
    setUp = fixtures.InstallerTests.setUp
    tearDown = fixtures.InstallerTests.tearDown
    cli = fixtures.InstallerTests.cli
    config = fixtures.InstallerTests.config

    url = 'https://factory.example/mcp'

    def ok(self, command, *args):
        code, output = self.cli(command, *args)
        self.assertEqual(code, 0, output)
        return output

    def test_selected_client_lifecycle_with_private_settings(self):
        secret = 'fixture-bearer-for-other-service'
        codex = self.home / '.codex/config.toml'
        codex.parent.mkdir()
        codex.write_text(f'[mcp_servers.other]\nprivate = "{secret}"\n')
        claude = self.home / '.claude.json'
        claude.write_text(json.dumps({'preferences': {'secret': secret}, 'mcpServers': {}}))
        original_claude = claude.read_bytes()

        args = ['--vinge-url', self.url, '--diff']
        self.assertNotIn(secret, self.ok('install', *args))
        self.assertFalse(self.state.exists())
        self.ok('install', *args, '--apply')
        self.assertEqual(tomllib.loads(codex.read_text())['mcp_servers']['vinge']['url'], self.url)
        self.ok('check')
        self.assertIn('0 change(s)', self.ok('update'))

        codex.write_text(codex.read_text() + '\n[other]\nsetting = true\n')
        second = 'https://replacement.example/mcp'
        self.ok('update', '--harness', 'codex', '--config', self.config({'vinge_url': second}), '--apply')
        self.assertIn(second, codex.read_text())
        self.assertIn(self.url, claude.read_text())
        self.ok('rollback', '--apply')
        self.assertIn(self.url, codex.read_text())
        self.ok('update', '--harness', 'claude', '--no-vinge', '--apply')
        self.assertEqual(claude.read_bytes(), original_claude)
        self.ok('uninstall', '--apply')
        self.assertEqual(tomllib.loads(codex.read_text()), {
            'mcp_servers': {'other': {'private': secret}}, 'other': {'setting': True}})

        def check_tree(node):
            if isinstance(node, dict):
                if node.get('kind') == 'file' and 'data' in node:
                    self.assertNotIn(secret.encode(), base64.b64decode(node['data']))
                for value in node.values():
                    check_tree(value)
            elif isinstance(node, list):
                for value in node:
                    check_tree(value)

        for path in [self.state / 'state.json', *(self.state / 'transactions').glob('*.json')]:
            text = path.read_text()
            self.assertNotIn(secret, text)
            check_tree(json.loads(text))

    def test_unowned_entry_and_unsafe_endpoint_block_writes(self):
        path = self.home / '.claude.json'
        before = '{"mcpServers":{"vinge":{"headers":{"Authorization":"fixture-token"}}}}'
        path.write_text(before)
        for url in [self.url, 'http://example/mcp', 'https://user:fixture-token@example/mcp',
                    'https://example/mcp?token=fixture-token', 'https://example/other']:
            with self.subTest(url=url):
                code, output = self.cli('install', '--harness', 'claude', '--vinge-url', url, '--apply', '--diff')
                self.assertEqual(code, 2, output)
                self.assertNotIn('fixture-token', output)
                self.assertFalse(self.state.exists())
                self.assertEqual(path.read_text(), before)

    def test_preexisting_empty_json_file_survives_removal(self):
        path = self.home / '.claude.json'
        path.touch(mode=0o640)
        self.ok('install', '--harness', 'claude', '--vinge-url', self.url, '--apply')
        self.ok('rollback', '--apply')
        self.assertEqual(path.read_bytes(), b'')
        self.ok('install', '--harness', 'claude', '--vinge-url', self.url, '--apply')
        self.ok('uninstall', '--apply')
        self.assertEqual(path.read_bytes(), b'')
        self.assertEqual(path.stat().st_mode & 0o777, 0o640)

    def test_interruption_and_drift(self):
        plan = installation(self.source, self.home, self.state, empty_state(),
                            {'vinge_url': self.url}, ['codex'], [], {})
        index = next(i for i, op in enumerate(plan.operations, 1) if 'settings_changes' in op)
        with self.assertRaises(OSError):
            apply(plan, self.state, fail_after=index)
        path = self.home / '.codex/config.toml'
        path.write_text(path.read_text() + '\n[other]\nvalue = "keep"\n')
        self.ok('recover', '--apply')
        self.assertEqual(tomllib.loads(path.read_text()), {'other': {'value': 'keep'}})
        self.ok('install', '--harness', 'codex', '--vinge-url', self.url, '--apply')
        path.write_text(path.read_text().replace(self.url, 'https://edited.example/mcp'))
        for command in ['check', 'uninstall', 'rollback']:
            self.assertEqual(self.cli(command)[0], 2)
        self.assertIn('vinge', load_state(self.state))
