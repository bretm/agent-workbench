import contextlib
import io
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

from workbench.storage import Conflict
from workbench.vinge_config import destination, read_entry, replace_entry


class VingeConfigTests(unittest.TestCase):
    def test_claude_user_path_follows_native_legacy_and_home_precedence(self):
        repo = Path(__file__).resolve().parents[1]
        adapter = json.loads((repo / 'adapters/claude.json').read_text())
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, clear=True):
            home = Path(tmp)
            root = home / '.claude'
            root.mkdir()
            self.assertEqual(destination(adapter, home, root), home / '.claude.json')
            os.environ['CLAUDE_CONFIG_DIR'] = str(root)
            self.assertEqual(destination(adapter, home, root), root / '.claude.json')
            legacy = root / '.config.json'
            legacy.touch()
            self.assertEqual(destination(adapter, home, root), legacy)

    def test_json_preserves_unrelated_bytes_even_when_client_reorders_entries(self):
        entry = {'url': 'https://fixture.test/mcp'}
        for text in ('{"unrelated": [ 1.2300, 2 ]}', '{"mcpServers": {"x":{}}}', '{"mcpServers":{}}'):
            with self.subTest(text=text):
                configured = replace_entry('json', text, entry)
                self.assertEqual(read_entry('json', configured), entry)
                self.assertEqual(replace_entry('json', configured, None, keep_empty='mcpServers' in text), text)
        moved = '{"mcpServers" : {"other":  {"command":"x"} , "vinge" : {}} , "keep":true}'
        self.assertEqual(replace_entry('json', moved, None),
                         '{"mcpServers" : {"other":  {"command":"x"} } , "keep":true}')

    def test_ambiguous_json_is_rejected_without_displaying_existing_settings(self):
        with self.assertRaisesRegex(Conflict, '^duplicate keys in MCP settings$'):
            read_entry('json', '{"mcpServers":{"fixture-sensitive":{},"fixture-sensitive":{}}}')

    def test_toml_preserves_table_like_multiline_text_and_float_values(self):
        text = 'temperature = nan\nprompt = """a table example\n[mcp_servers.vinge]\n"""\n'
        entry = {'url': 'https://fixture.test/mcp', 'bearer_token_env_var': 'VINGE_OPERATOR_TOKEN'}
        configured = replace_entry('toml', text, entry)
        self.assertEqual(replace_entry('toml', configured, None), text)

    def test_toml_restores_missing_final_newline_and_keeps_subsequent_edits_valid(self):
        text = 'model = "default"'
        entry = {'url': 'https://fixture.test/mcp', 'bearer_token_env_var': 'VINGE_OPERATOR_TOKEN'}
        configured = replace_entry('toml', text, entry)
        self.assertEqual(read_entry('toml', configured), entry)
        self.assertEqual(replace_entry('toml', configured, None), text)
        added = '[mcp_servers.other]\nurl = "https://other.test/mcp"\n'
        self.assertEqual(replace_entry('toml', configured + added, None), text + '\n' + added)


class VingeBridgeTests(unittest.TestCase):
    bridge = Path(__file__).resolve().parents[1] / 'runtime/vinge-mcp.py'

    def run_bridge(self, messages, responses):
        stream = io.BytesIO(b''.join(json.dumps(m).encode() + b'\n' for m in messages))
        out = io.StringIO()
        token = 'disposable-bridge-credential'
        with (patch.dict(os.environ, VINGE_OPERATOR_TOKEN=token),
              patch.object(sys, 'argv', [str(self.bridge), 'https://private.test:444/mcp']),
              patch.object(sys, 'stdin', io.TextIOWrapper(stream)),
              patch('http.client.HTTPSConnection') as dial,
              contextlib.redirect_stdout(out)):
            dial.return_value.getresponse.side_effect = responses
            runpy.run_path(str(self.bridge), run_name='__main__')
        return [json.loads(line) for line in out.getvalue().splitlines()], dial

    def test_rejected_requests_neither_follow_redirects_nor_print_private_content(self):
        response = io.BytesIO(b'private failure detail')
        response.status = 307
        messages = [{'jsonrpc': '2.0', 'id': 12, 'method': 'tools/list'}]
        replies, dial = self.run_bridge(messages, [response])
        self.assertEqual(dial.call_count, 1)
        self.assertEqual(dial.call_args.args, ('private.test', 444))
        self.assertEqual(replies[0]['id'], 12)
        self.assertLess(replies[0]['error']['code'], 0)
        self.assertNotIn('disposable-bridge-credential', str(replies))
        self.assertNotIn('private failure detail', str(replies))

    def test_stateless_transport_negotiates_version_and_omits_notification_reply(self):
        response = io.BytesIO(b'{"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2025-06-18"}}')
        response.status = 200
        accepted = io.BytesIO()
        accepted.status = 202
        messages = [{'jsonrpc': '2.0', 'id': 1, 'method': 'initialize'},
                    {'jsonrpc': '2.0', 'method': 'notifications/initialized'}]
        replies, dial = self.run_bridge(messages, [response, accepted])
        self.assertEqual(len(replies), 1)
        requests = dial.return_value.request.call_args_list
        self.assertEqual(requests[0].args[0:2], ('POST', '/mcp'))
        self.assertNotIn('MCP-Protocol-Version', requests[0].args[3])
        self.assertEqual(requests[1].args[3]['MCP-Protocol-Version'], '2025-06-18')
        self.assertEqual(requests[1].args[3]['Authorization'], 'Bearer disposable-bridge-credential')
