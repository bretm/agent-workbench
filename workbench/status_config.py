"""Native status-line preferences and scoped edits."""
import json
from pathlib import Path
import re
import shlex
import sys
import tomllib

from .storage import Conflict
from .vinge_config import _insert, _json_member, _unique_object


def validate_adapter(spec):
    if not isinstance(spec, dict) or not isinstance(spec.get('settings_file'), str):
        raise Conflict('invalid status-line adapter contract')
    if not Path(spec['settings_file']).parts:
        raise Conflict('missing status-line settings path')
    if spec.get('format') == 'status-toml':
        if (set(spec) != {'settings_file', 'format', 'values'} or
                not isinstance(spec['values'], dict) or set(spec['values']) !=
                {'status_line', 'status_line_use_colors'} or
                not isinstance(spec['values']['status_line'], list) or
                not all(isinstance(item, str) for item in spec['values']['status_line']) or
                type(spec['values']['status_line_use_colors']) is not bool):
            raise Conflict('invalid TOML status-line adapter contract')
    elif spec.get('format') == 'status-json':
        common = {'settings_file', 'format', 'key'}
        if (set(spec) == common | {'script'} and spec['key'] == 'statusLine' and
                isinstance(spec['script'], str) and Path(spec['script']).parts and
                Path(spec['script']).parts[0] == 'runtime' and Path(spec['script']).suffix == '.py'):
            return
        if (set(spec) == common | {'value'} and spec['key'] == 'usageIndicators' and
                isinstance(spec['value'], list) and
                all(isinstance(item, str) for item in spec['value'])):
            return
        raise Conflict('invalid JSON status-line adapter contract')
    else:
        raise Conflict('unsupported status-line settings format')


def desired(spec, release):
    if spec['format'] == 'status-toml':
        return spec['values']
    if 'script' in spec:
        return {spec['key']: {
            'type': 'command',
            'command': shlex.join([sys.executable, '-I', str(release / spec['script'])]),
        }}
    return {spec['key']: spec['value']}


def settings_data(fmt, text):
    try:
        data = (tomllib.loads(text, parse_float=lambda value: ('float', value))
                if fmt == 'status-toml' else
                json.loads(text, object_pairs_hook=_unique_object) if text else {})
    except (ValueError, RecursionError, Conflict):
        raise Conflict('cannot parse client settings for status line') from None
    if not isinstance(data, dict) or fmt == 'status-toml' and not isinstance(data.get('tui', {}), dict):
        raise Conflict('expected an object for status-line settings')
    return data


def read_values(fmt, text, keys):
    data = settings_data(fmt, text)
    if fmt == 'status-toml':
        data = data.get('tui', {})
        if 'status_line_use_colors' in data and type(data['status_line_use_colors']) is not bool:
            raise Conflict('tui.status_line_use_colors must be a boolean')
    return {key: data[key] for key in keys if key in data}


def replace_json_member(text, key, values):
    """Edit one top-level member, preserving unrelated settings bytes."""
    text = text or '{}\n'
    start = text.index('{')
    member = _json_member(text, start, key)
    if member is None:
        return _insert(text, start, key, values[key]) if key in values else text
    if key in values:
        return text[:member[1]] + json.dumps(values[key], ensure_ascii=False) + text[member[2]:]
    return text[:member[0]] + text[member[3]:]


_TUI_HEADER = re.compile(r"""^[ \t]*\[[ \t]*(?:tui|'tui'|"tui")[ \t]*\][ \t]*(?:#.*)?$""")
_CREATED_HEADER = '[tui] # agent-workbench status line'
_MANAGED_TUI_HEADER = '[tui] # agent-workbench TUI settings'


def replace_toml(text, before, after):
    """Edit managed keys in the TUI table, checking that other TOML values survive."""
    data = settings_data('status-toml', text)
    lines = text.splitlines(keepends=True)
    headers = [index for index, line in enumerate(lines) if _TUI_HEADER.fullmatch(line.rstrip('\r\n'))]
    if len(headers) > 1:
        raise Conflict('cannot safely locate the TOML TUI table')
    if headers:
        header = headers[0]
        if not lines[header].endswith('\n'):
            lines[header] += '\n'
    else:
        if text and not text.endswith('\n'):
            lines[-1] += '\n'
        header = len(lines)
        lines.append(_MANAGED_TUI_HEADER + '\n')
    end = next((index for index in range(header + 1, len(lines))
                if lines[index].lstrip().startswith('[')), len(lines))
    for key in before:
        if key in after and before[key] == after[key]:
            continue
        if type(before[key]) is bool and type(after.get(key)) is bool:
            pattern = re.compile(rf'''^[ \t]*(?:{key}|'{key}'|"{key}")[ \t]*=[ \t]*'''
                                 rf'''({json.dumps(before[key])})(?=[ \t]*(?:#|\r?$))''')
            matches = [(i, match) for i in range(header + 1, end) if (match := pattern.match(lines[i]))]
            if len(matches) != 1:
                raise Conflict(f'cannot safely locate tui.{key} in the TOML table')
            index, match = matches[0]
            line = lines[index]
            lines[index] = line[:match.start(1)] + json.dumps(after[key]) + line[match.end(1):]
            continue
        generated = f'{key} = {json.dumps(before[key])}\n'
        try:
            index = lines.index(generated, header + 1, end)
        except ValueError:
            raise Conflict('cannot safely locate the managed TOML status-line setting') from None
        del lines[index]
        end -= 1
    for key, value in reversed(list(after.items())):
        if key not in before or (before[key] != value and not (type(before[key]) is type(value) is bool)):
            lines.insert(header + 1, f'{key} = {json.dumps(value)}\n')
    tui = data.setdefault('tui', {})
    for key in before.keys() - after.keys():
        del tui[key]
    tui.update(after)
    if not tui and lines[header].rstrip('\r\n') in {_CREATED_HEADER, _MANAGED_TUI_HEADER}:
        del lines[header]
        del data['tui']
    result = ''.join(lines)
    if settings_data('status-toml', result) != data:
        raise Conflict('editing the TUI table would change unrelated TOML settings')
    return result
