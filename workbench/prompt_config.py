"""Read and edit only the native settings used by the quiet-prompts preset."""
import json
from pathlib import Path
import re

from .status_config import replace_json_member, replace_toml, settings_data
from .storage import Conflict
from .vinge_config import _insert, _json_member


def validate_adapter(spec):
    if (not isinstance(spec, dict) or set(spec) != {'settings_file', 'format', 'values'}
            or not isinstance(spec['settings_file'], str) or not Path(spec['settings_file']).parts
            or spec['format'] not in ('toml', 'json')
            or not isinstance(spec['values'], dict) or not spec['values']):
        raise Conflict('invalid quiet-prompts adapter contract')
    pattern = r'[a-zA-Z_][a-zA-Z_0-9]*'
    for key, value in spec['values'].items():
        if spec['format'] == 'toml':
            valid = re.fullmatch(pattern, key) and type(value) is bool
        else:
            valid = re.fullmatch(rf'{pattern}(?:\.{pattern})?', key) and type(value) in (bool, str)
        if not valid:
            raise Conflict('invalid quiet-prompts setting in adapter')


def read(text, change, keys):
    if change['format'] == 'prompt-toml':
        data = settings_data('status-toml', text).get('tui', {})
    else:
        data = settings_data('status-json', text)
        if parent := change.get('parent'):
            data = data.get(parent, {})
            if not isinstance(data, dict):
                raise Conflict(f'expected an object at {parent} for quiet prompts')
    return {key: data[key] for key in keys if key in data}


def same_values(found, expected):
    return found == expected and all(type(found[key]) is type(value) for key, value in expected.items())


def changes(spec, text):
    values = spec['values']
    if spec['format'] == 'toml':
        candidates = [({'format': 'prompt-toml'}, values)]
    else:
        data = settings_data('status-json', text)
        candidates = []
        for path, value in values.items():
            parent, _, key = path.rpartition('.')
            metadata = {'format': 'prompt-json', 'key': key}
            if parent:
                metadata.update(parent=parent, keep_parent=parent in data)
            candidates.append((metadata, {key: value}))
    for metadata, desired in candidates:
        found = read(text, metadata, desired)
        for key, value in found.items():
            if type(value) is not type(desired[key]):
                raise Conflict(f'unexpected value type for quiet-prompts setting {key}')
        changed = {key: value for key, value in desired.items() if key not in found or found[key] != value}
        if changed:
            yield {**metadata, 'before': {key: found[key] for key in changed if key in found}, 'after': changed}


def replace(text, change, before, after):
    if change['format'] == 'prompt-toml':
        return replace_toml(text, before, after)
    key = change['key']
    if not (parent := change.get('parent')):
        return replace_json_member(text, key, after)
    text = text or '{}\n'
    start = text.index('{')
    container = _json_member(text, start, parent)
    if container is None:
        return _insert(text, start, parent, after)
    member = _json_member(text, container[1], key)
    if member is None:
        return _insert(text, container[1], key, after[key])
    if key in after:
        return text[:member[1]] + json.dumps(after[key], ensure_ascii=False) + text[member[2]:]
    if not change['keep_parent'] and set(settings_data('status-json', text)[parent]) == {key}:
        member = container
    return text[:member[0]] + text[member[3]:]
