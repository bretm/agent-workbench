"""Edit a single workstation MCP server without copying settings into workbench state."""
import json
import os
from pathlib import Path
import re
import sys
import tomllib

from .storage import Conflict


def validate_adapter(adapter):
    spec = adapter.get('vinge_mcp')
    if spec is None:
        return
    if (not isinstance(spec, dict)
            or set(spec) != {'settings_file', 'format', 'location', 'transport'}
            or (spec['format'], spec['transport']) not in (
                ('toml', 'bearer-env'), ('json', 'header-env'), ('json', 'stdio'))
            or spec['location'] not in ('harness', 'claude-user')
            or not isinstance(spec['settings_file'], str)):
        raise Conflict('invalid Vinge MCP adapter contract')
    path = Path(spec['settings_file'])
    if path.is_absolute() or not path.parts or '..' in path.parts:
        raise Conflict('unsafe Vinge MCP settings path')


def destination(adapter, home, harness_home):
    spec = adapter['vinge_mcp']
    root = harness_home
    if spec['location'] == 'claude-user':
        legacy = harness_home / '.config.json'
        if legacy.exists() or legacy.is_symlink():
            return legacy
        if harness_home == home / adapter['home_directory'] and not os.environ.get(adapter['home_environment']):
            root = home
    return root / spec['settings_file']


def desired(adapter, url, release):
    transport = adapter['vinge_mcp']['transport']
    if transport == 'bearer-env':
        return {'url': url, 'bearer_token_env_var': 'VINGE_OPERATOR_TOKEN'}
    if transport == 'header-env':
        return {'type': 'http', 'url': url, 'headers': {'Authorization': 'Bearer ${VINGE_OPERATOR_TOKEN}'}}
    if transport == 'stdio':
        return {'command': sys.executable, 'args': ['-I', str(release / 'runtime' / 'vinge-mcp.py'), url]}
    raise Conflict('unsupported Vinge MCP transport')


def _unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise Conflict('duplicate keys in MCP settings')
        obj[key] = value
    return obj


def _settings(fmt, text):
    if not text:
        return {}
    try:
        if fmt == 'toml':
            # Compare unchanged TOML float literals exactly, including NaN.
            data = tomllib.loads(text, parse_float=lambda literal: ('float', literal))
        else:
            data = json.loads(text, object_pairs_hook=_unique_object)
    except (ValueError, RecursionError):
        raise Conflict('cannot parse MCP settings') from None
    if not isinstance(data, dict):
        raise Conflict('MCP settings must be an object')
    return data


def read_entry(fmt, text):
    servers = _settings(fmt, text).get('mcp_servers' if fmt == 'toml' else 'mcpServers', {})
    if not isinstance(servers, dict) or ('vinge' in servers and not isinstance(servers['vinge'], dict)):
        raise Conflict('expected an MCP server map with object entries')
    return servers.get('vinge')


def _json_member(text, start, key):
    """Locate the key and value boundaries inside a validated JSON object."""
    decode = json.JSONDecoder().raw_decode
    whitespace = re.compile(r'[ \t\r\n]*').match
    pos = whitespace(text, start + 1).end()
    previous_comma = None
    while text[pos] != '}':
        name, end = decode(text, pos)
        value_start = whitespace(text, whitespace(text, end).end() + 1).end()
        _, value_end = decode(text, value_start)
        delimiter = whitespace(text, value_end).end()
        if name == key:
            if text[delimiter] == ',':
                return pos, value_start, value_end, delimiter + 1
            return previous_comma if previous_comma is not None else pos, value_start, value_end, value_end
        if text[delimiter] == '}':
            break
        previous_comma = delimiter
        pos = whitespace(text, delimiter + 1).end()
    return None


def _insert(text, obj_start, key, value):
    pos = obj_start + 1
    comma = '' if text[pos:].lstrip().startswith('}') else ','
    return text[:pos] + json.dumps(key) + ': ' + json.dumps(value, ensure_ascii=False) + comma + text[pos:]


def _replace_json(text, entry, keep_empty):
    data = _settings('json', text)
    text = text or '{}\n'
    start = text.index('{')
    servers = _json_member(text, start, 'mcpServers')
    if servers is None:
        return _insert(text, start, 'mcpServers', {'vinge': entry}) if entry is not None else text
    member = _json_member(text, servers[1], 'vinge')
    if member is None:
        return _insert(text, servers[1], 'vinge', entry) if entry is not None else text
    if entry is not None:
        return text[:member[1]] + json.dumps(entry, ensure_ascii=False) + text[member[2]:]
    remove = servers if len(data['mcpServers']) == 1 and not keep_empty else member
    return text[:remove[0]] + text[remove[3]:]


_HEADER = re.compile(r'''^[ \t]*\[[ \t]*(?:mcp_servers|"mcp_servers"|'mcp_servers')[ \t]*\.[ \t]*(?:vinge|"vinge"|'vinge')[ \t]*\][ \t]*(?:\#.*)?$''')
_MANAGED = ' # agent-workbench Vinge MCP'
_ADDED_LINE_BREAK = ' (added preceding line break)'
_FIELD = re.compile(r'''^[ \t]*(?:url|bearer_token_env_var|"url"|"bearer_token_env_var"|'url'|'bearer_token_env_var')[ \t]*=''')


def _replace_toml(text, entry):
    data = _settings('toml', text)
    servers = data.setdefault('mcp_servers', {})
    if 'vinge' in servers:
        lines = text.splitlines(keepends=True)
        headers = [i for i, line in enumerate(lines) if _HEADER.fullmatch(line.rstrip('\r\n'))]
        if len(headers) != 1:
            headers = [i for i in headers if _MANAGED in lines[i]]
        if len(headers) != 1:
            raise Conflict('cannot safely locate the Vinge MCP table')
        start = headers[0]
        end = next((i for i in range(start + 1, len(lines)) if lines[i].lstrip().startswith('[')), len(lines))
        before = ''.join(lines[:start])
        after = ''.join(line for line in lines[start + 1:end] if not _FIELD.match(line)) + ''.join(lines[end:])
        if not after and lines[start].rstrip('\r\n').endswith(_ADDED_LINE_BREAK):
            before = before.removesuffix('\n')
        text = before + after
        del servers['vinge']
    if entry is not None:
        servers['vinge'] = entry
        header = '[mcp_servers.vinge]' + _MANAGED
        if text and not text.endswith('\n'):
            text += '\n'
            header += _ADDED_LINE_BREAK
        text += header + '\n' + ''.join(f'{key} = {json.dumps(value)}\n' for key, value in entry.items())
    result = _settings('toml', text)
    result.setdefault('mcp_servers', {})
    if result != data:
        raise Conflict('editing the Vinge table would change unrelated TOML settings')
    return text


def replace_entry(fmt, text, entry, *, keep_empty=False):
    current = read_entry(fmt, text)
    if current == entry:
        return text
    if fmt == 'toml':
        return _replace_toml(text, entry)
    return _replace_json(text, entry, keep_empty)
