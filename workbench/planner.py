"""Manifest-driven desired state; no writes during discovery or planning."""
import json
import os
from pathlib import Path
import re
import shutil
import shlex
import subprocess
from urllib.parse import urlsplit

from .storage import (Conflict, SECTION_TYPES, block, decode, digest, file_value, matches,
                      permission_data, permission_value, replace_block, section, settings_text, settings_value, snapshot, toml_origin)
from .vinge_config import destination, desired, read_entry, validate_adapter
from . import prompt_config, status_config


def read_json(path, default=None):
    return json.loads(path.read_text()) if path.exists() else default


def default_harnesses(manifest):
    """Return the candidate adapters for fresh-install detection."""
    return manifest.get('default_harnesses', manifest['harnesses'])


def select_harnesses(source, manifest, harnesses=None, config=None, state=None, *, workflow_reset=False):
    """Explicit and recorded targets win; otherwise detect installed candidates."""
    selected = harnesses or (config or {}).get('harnesses') or (state or {}).get('harnesses')
    if selected:
        return list(dict.fromkeys(selected))
    detected = []
    for name in default_harnesses(manifest):
        adapter = read_json(source / 'adapters' / f'{name}.json')
        if workflow_reset and 'workflow_reset' not in adapter:
            continue
        if shutil.which(adapter['executable']):
            detected.append(name)
    if not detected:
        capability = ' with verified workflow-reset support' if workflow_reset else ''
        raise Conflict(f'No supported agent clients{capability} found on PATH; install a supported client or select one explicitly with --harness.')
    return detected


def harness_root(adapter, home, override=None):
    variable = adapter.get('home_environment')
    environment = os.environ.get(variable) if variable else None
    return Path(override or environment or home / adapter['home_directory']).expanduser().absolute()


def alternate_skill_roots(adapter, root):
    paths = [adapter['alternate_skill_directory']] if adapter['alternate_skill_directory'] else []
    return [root / p for p in dict.fromkeys(paths + adapter.get('additional_skill_directories', []))]


def validate(source):
    manifest = read_json(source / 'workbench.json')
    if not manifest or manifest.get('schema') != 1:
        raise Conflict('workbench.json: unsupported or missing schema')
    defaults = default_harnesses(manifest)
    if not isinstance(defaults, list) or not defaults or any(x not in manifest['harnesses'] for x in defaults):
        raise Conflict('default_harnesses must select supported harnesses')
    skills = manifest['skills']
    for name, spec in skills.items():
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name) or len(name) > 64:
            raise Conflict(f'invalid skill name: {name}')
        p = source / 'skills' / name / 'SKILL.md'
        text = p.read_text()
        front = text.split('---', 2)
        if len(front) != 3 or front[0].strip():
            raise Conflict(f'{p}: missing frontmatter')
        fields = dict(line.split(':', 1) for line in front[1].strip().splitlines())
        if fields.get('name', '').strip() != name or not fields.get('description', '').strip():
            raise Conflict(f'{p}: name/description missing or incorrect')
        if set(fields) != {'name', 'description'}:
            raise Conflict(f'{p}: shared metadata must remain portable name/description')
        for dep in spec['dependencies']:
            if dep not in skills:
                raise Conflict(f'{name}: missing dependency {dep}')
        for target in re.findall(r'\]\(([^)]+)\)', text):
            if '://' in target:
                continue
            resolved = (p.parent / target).resolve()
            if not resolved.is_relative_to(source.resolve()) or not resolved.is_file():
                raise Conflict(f'{p}: missing or escaping reference {target}')
    visiting, visited = set(), set()
    def visit(name):
        if name in visiting:
            raise Conflict(f'cyclic dependency: {name}')
        if name in visited:
            return
        visiting.add(name)
        for dep in skills[name]['dependencies']:
            visit(dep)
        visiting.remove(name)
        visited.add(name)
    for name in skills:
        visit(name)
    for harness in manifest['harnesses']:
        adapter = read_json(source / 'adapters' / f'{harness}.json')
        if not adapter or adapter.get('schema') != 1:
            raise Conflict(f'invalid adapter {harness}')
        paths = [adapter[k] for k in ['instruction_file', 'skill_directory', 'home_directory']]
        paths += adapter['shadow_files'] + adapter['project_shadow_files'] + adapter['project_skill_directories']
        paths += [adapter[k] for k in ['project_bridge', 'alternate_skill_directory'] if adapter[k]]
        paths += adapter.get('additional_skill_directories', [])
        validate_adapter(adapter)
        if 'status_line' in adapter:
            status = adapter['status_line']
            status_config.validate_adapter(status)
            paths.append(status['settings_file'])
            if 'script' in status:
                paths.append(status['script'])
        if 'quiet_prompts' in adapter:
            prompts = adapter['quiet_prompts']
            prompt_config.validate_adapter(prompts)
            paths.append(prompts['settings_file'])
        read_permissions = adapter.get('read_permissions')
        if read_permissions is not None:
            if (not isinstance(read_permissions, dict)
                    or set(read_permissions) != {'settings_file', 'user_directories'}
                    or not isinstance(read_permissions['settings_file'], str)
                    or not Path(read_permissions['settings_file']).parts
                    or not isinstance(read_permissions['user_directories'], list)
                    or not read_permissions['user_directories']
                    or any(not isinstance(p, str) or not Path(p).parts
                           for p in read_permissions['user_directories'])):
                raise Conflict(f'{harness}: invalid read_permissions contract')
            paths += [read_permissions['settings_file'], *read_permissions['user_directories']]
        reset = adapter.get('workflow_reset')
        if reset:
            paths += reset['harness_paths'] + reset['user_paths'] + [reset['settings_file']] + reset['additional_settings_files']
            for field in ['builtin_skill_directories', 'preserved_skill_directories']:
                directories = reset.get(field, [])
                if not isinstance(directories, list) or any(not isinstance(name, str) or not name
                        or Path(name).name != name or name in {'.', '..'} for name in directories):
                    raise Conflict(f'{harness}: {field} must contain single directory names')
        for key in paths:
            rel = Path(key)
            if rel.is_absolute() or '..' in rel.parts:
                raise Conflict(f'unsafe adapter path {key}')
    for rel in ['LICENSE', manifest['agreements'], *['reference/' + x for x in manifest['references']]]:
        if not (source / rel).is_file():
            raise Conflict(f'missing canonical content {rel}')
    runtime = runtime_files(source, manifest) + ['workbench/__init__.py', 'workbench/context.py', 'workbench/model_guidance.py']
    for rel in runtime:
        path = source / rel
        if path.is_symlink() or not path.is_file():
            raise Conflict(f'missing or linked private runtime: {rel}')
    return manifest


def runtime_files(source, manifest):
    scripts = ['runtime/awb-local.py']
    for name in manifest['harnesses']:
        adapter = read_json(source / 'adapters' / f'{name}.json')
        if (adapter.get('vinge_mcp') or {}).get('transport') == 'stdio':
            scripts.append('runtime/vinge-mcp.py')
        if script := adapter.get('status_line', {}).get('script'):
            scripts.append(script)
    return list(dict.fromkeys(scripts))


def pack(source, manifest):
    files = {}
    for directory in ['skills', 'reference']:
        for p in sorted((source / directory).rglob('*')):
            if p.is_symlink():
                raise Conflict(f'canonical content must not have machine-specific symlinks: {p}')
            if p.is_file():
                rel = p.relative_to(source)
                if directory == 'skills' and rel.parts[1] not in manifest['skills']:
                    continue
                files[str(rel)] = p.read_text()
    files['LICENSE'] = (source / 'LICENSE').read_text()
    files['agreements/working.md'] = (source / manifest['agreements']).read_text()
    files['workbench.json'] = (source / 'workbench.json').read_text()
    for harness in manifest['harnesses']:
        files[f'adapters/{harness}.json'] = (source / 'adapters' / f'{harness}.json').read_text()
    for rel in runtime_files(source, manifest):
        files[rel] = (source / rel).read_text()
    for name in ['__init__.py', 'context.py', 'model_guidance.py']:
        files['runtime/workbench/' + name] = (source / 'workbench' / name).read_text()
    return files



def named_collisions(directory, manifest, excluded=frozenset()):
    """Inspect only skill metadata, not arbitrary files or harness history."""
    if not directory.is_dir():
        return []
    names = set(manifest['skills']) | set(manifest['competing_skills'])
    found = []
    for p in sorted(directory.iterdir()):
        if p.name in excluded:
            continue
        skill = p / 'SKILL.md'
        if p.name in names:
            found.append(p)
        elif skill.is_file():
            match = re.search(r'^name:\s*[\'\"]?([a-z0-9-]+)', skill.read_text()[:4000], re.M)
            if match and match[1] in names:
                found.append(p)
    return found


def empty_state():
    return {'schema': 1, 'entries': {}, 'harnesses': [], 'repositories': []}


def require_repo(path):
    path = Path(path).expanduser().resolve()
    result = subprocess.run(['git', '-C', str(path), 'rev-parse', '--show-toplevel'],
                            text=True, capture_output=True, timeout=10)
    if result.returncode or Path(result.stdout.strip()).resolve() != path:
        raise Conflict(f'{path}: select a Git repository/worktree root')
    return path


def validate_vinge_url(url):
    error = 'Vinge requires an HTTPS URL ending in /mcp with no credentials, query or fragment'
    if not isinstance(url, str) or not re.fullmatch(r'https://(?:[A-Za-z0-9.-]+|\[[A-Fa-f0-9:.]+\])(?::[0-9]+)?/mcp', url):
        raise Conflict(error)
    try:
        endpoint = urlsplit(url)
        if not endpoint.hostname or endpoint.port == 0:
            raise Conflict(error)
    except ValueError:
        raise Conflict(error) from None


def scoped_state(state):
    """Upgrade legacy reset records before a new journal copies them."""
    for key, entry in list(state['entries'].items()):
        if entry['type'] == 'toml-section' and 'original' in entry:
            state['entries'][key] = {'type': 'toml-section', 'block': entry['block'],
                                     'origin': toml_origin(entry['original'])}
    return state


def scoped_read_grants(op):
    """Describe a permission edit when another owned key shares its transaction."""
    change = {'format': 'read-grants', 'before': op['before_rules'], 'after': op['after_rules'],
              'mode': op['before'].get('mode', op['after'].get('mode', 0o600))}
    for side in ('before', 'after'):
        value = op[side]
        data = permission_data(value)
        change[side + '_absent'] = value['kind'] == 'absent'
        change[side + '_empty'] = value['kind'] == 'file' and not value['data']
        change[side + '_permissions'] = 'permissions' in data
        change[side + '_allow'] = 'allow' in data.get('permissions', {})
    return change


class Plan:
    def __init__(self, state):
        self.previous = state
        self.next = json.loads(json.dumps(state))
        self.operations = []
        self.messages = []
        self.conflicts = []
        self.overlay = {}
        self.reset_instructions = set()

    def current(self, path):
        key = str(path)
        return self.overlay[key] if key in self.overlay else snapshot(Path(path))

    def settings_origin(self, path, current):
        # A later feature can be the last one removed from the shared file.
        for group in ('vinge', 'status_lines', 'quiet_prompts'):
            for record in self.next.get(group, {}).values():
                if record['path'] == str(path):
                    return {'created': record['created'], 'empty_file': record.get('empty_file', False)}
        entry = self.next['entries'].get(str(path), {})
        if entry.get('type') == 'toml-section' and entry['origin']['absent']:
            return {'created': True, 'empty_file': False}
        original = entry.get('original', current) if entry.get('type') == 'json-permissions' else current
        return {'created': original['kind'] == 'absent',
                'empty_file': original['kind'] == 'file' and not original['data']}

    def operation(self, op):
        """Coalesce reset and installation of one path into one reversible operation."""
        prior = next((x for x in self.operations if x['path'] == op['path']), None)
        if prior:
            if 'settings_changes' in op or 'settings_changes' in prior:
                for change in (prior, op):
                    if change['type'] == 'json-permissions':
                        change['settings_changes'] = [scoped_read_grants(change)]
                if not ('settings_changes' in op and 'settings_changes' in prior):
                    raise Conflict(f'{op["path"]}: overlapping client settings and whole-file operations')
                op['settings_changes'] = prior['settings_changes'] + op['settings_changes']
            op['before'] = prior['before']
            self.operations.remove(prior)
        if op['before']['kind'] == 'tree' or op['after']['kind'] == 'tree':
            op['type'] = 'tree'
        self.operations.append(op)
        self.overlay[op['path']] = op['after']

    def configure_status_line(self, name, adapter, root, release, mode):
        previous = self.next.get('status_lines', {}).get(name)
        if mode == 'disable':
            if previous:
                self.remove_status_line(name, previous)
            return
        if not mode and not previous:
            return
        if not (spec := adapter.get('status_line')):
            raise Conflict(f'{name}: adapter does not support status-line configuration')
        path = root / spec['settings_file']
        if previous and previous['path'] != str(path):
            self.remove_status_line(name, previous)
            previous = None
        fmt = spec['format']
        current = self.current(path)
        text = settings_text(current)
        wanted = status_config.desired(spec, release)
        if fmt == 'status-json' and spec['key'] == 'usageIndicators':
            custom = status_config.settings_data(fmt, text).get('statusLine')
            if isinstance(custom, dict) and custom.get('command') and custom.get('enabled', True) and not custom.get('stack_with_default'):
                raise Conflict(f'{path}: custom status line hides native quota indicators; keep the built-in row or disable the custom command')
        if previous and (fmt != previous['format'] or set(wanted) != set(previous['keys'])):
            raise Conflict(f'{path}: status-line adapter settings changed; disable before switching formats or keys')
        found = status_config.read_values(fmt, text, wanted)
        if previous and found != previous['entry']:
            raise Conflict(f'{path}: locally modified managed status line')
        if not previous and any(value != wanted[key] for key, value in found.items()):
            if mode != 'replace' or fmt != 'status-json':
                hint = 'preview --replace-status-line to replace it' if fmt == 'status-json' else 'remove the conflicting keys before opting in'
                raise Conflict(f'{path}: existing status-line preferences differ; {hint}')
        record = previous or {
            'path': str(path), 'format': fmt, 'keys': list(wanted),
            'original': found, **self.settings_origin(path, current),
        }
        if found != wanted:
            self.set_status_line(path, record, found, wanted)
        self.next.setdefault('status_lines', {})[name] = {**record, 'entry': wanted}
        self.messages.append(f'{"OK" if found == wanted else "CONFIGURE"} {path}: status line')

    def set_status_line(self, path, record, before, after, *, restore=False):
        fmt = record['format']
        change = {'format': fmt, 'before': before, 'after': after,
                  'after_absent': restore and record['created'],
                  'after_empty': restore and record['empty_file']}
        if fmt == 'status-json':
            change['key'] = record['keys'][0]
        self.setting(path, change)

    def remove_status_line(self, name, record):
        path = Path(record['path'])
        found = status_config.read_values(record['format'], settings_text(self.current(path)), record['keys'])
        if found != record['entry']:
            raise Conflict(f'{path}: locally modified managed status line')
        if found != record['original']:
            self.set_status_line(path, record, found, record['original'], restore=True)
        del self.next['status_lines'][name]
        if not self.next['status_lines']:
            del self.next['status_lines']
        self.messages.append(f'RESTORE status line in {path}')

    def configure_quiet_prompts(self, name, adapter, root, enabled):
        previous = self.next.get('quiet_prompts', {}).get(name)
        if enabled is False:
            if previous:
                self.remove_quiet_prompts(name, previous)
            return
        if not enabled and not previous:
            return
        if not (spec := adapter.get('quiet_prompts')):
            raise Conflict(f'{name}: adapter does not support quiet prompts')
        path = root / spec['settings_file']
        if previous:
            if previous['path'] == str(path):
                return
            self.remove_quiet_prompts(name, previous)
        current = self.current(path)
        changes = list(prompt_config.changes(spec, settings_text(current)))
        for change in changes:
            self.setting(path, {**change, 'after_absent': False})
        self.next.setdefault('quiet_prompts', {})[name] = {
            'path': str(path), 'changes': changes,
            **self.settings_origin(path, current),
        }
        self.messages.append(f'{"CONFIGURE" if changes else "OK"} {path}: quiet prompts')

    def remove_quiet_prompts(self, name, record):
        path = Path(record['path'])
        verify_quiet_prompts(record, self.current(path))
        for change in reversed(record['changes']):
            self.setting(path, {**change, 'before': change['after'], 'after': change['before'],
                                'after_absent': record['created'], 'after_empty': record['empty_file']})
        del self.next['quiet_prompts'][name]
        if not self.next['quiet_prompts']:
            del self.next['quiet_prompts']
        self.messages.append(f'RESTORE prompt preferences in {path}')

    def add(self, path, value, kind='file', managed=None, migration=None):
        path = Path(path)
        key = str(path)
        current = self.current(path)
        entry = self.next['entries'].get(key)
        if entry and key not in self.overlay and not matches(path, entry):
            raise Conflict(f'{path}: locally modified managed content')
        if kind == 'toml-section':
            if entry and entry['type'] != kind:
                raise Conflict(f'{path}: overlapping configuration ownership')
            if not entry and block(settings_text(current), kind) is not None:
                raise Conflict(f'{path}: unowned managed markers; refusing adoption')
            origin = entry['origin'] if entry else toml_origin(current)
            self.set_block(path, entry, managed, origin)
            return
        if kind in SECTION_TYPES:
            if current['kind'] not in {'absent', 'file'}:
                raise Conflict(f'{path}: refusing to modify linked instruction file')
            text = decode(current) if current['kind'] == 'file' else ''
            old = block(text, kind)
            if old and not entry:
                raise Conflict(f'{path}: unowned managed markers; refusing adoption')
            mode = current.get('mode', entry['original'].get('mode', 0o644) if entry else 0o644)
            value = file_value(replace_block(text, old, managed), mode)
            record = {'type': 'reset-section' if key in self.reset_instructions or entry and entry['type'] == 'reset-section' else kind, 'block': managed, 'expected': value,
                      'original': entry['original'] if entry else current}
        else:
            if current['kind'] != 'absent' and not entry:
                if not migration or current != {'kind': 'link', 'target': migration}:
                    raise Conflict(f'{path}: existing unowned {current["kind"]}; explicit migration required')
            record = {'type': kind, 'expected': value,
                      'original': entry['original'] if entry else current}
        self.next['entries'][key] = record
        if current == value:
            self.messages.append(f'OK {path}')
            return
        op = {'path': key, 'type': kind, 'before': current, 'after': value}
        if kind in SECTION_TYPES:
            op.update(before_block=old, after_block=managed)
            if key in self.reset_instructions:
                op['type'] = 'reset-section'
        self.operation(op)
        action = 'merge section' if kind in SECTION_TYPES else ('link' if value['kind'] == 'link' else 'generate')
        if migration:
            action = 'replace explicitly selected link'
        self.messages.append(f'{action.upper()} {path}' + (f' -> {value["target"]}' if value['kind'] == 'link' else ''))

    def setting(self, path, change):
        current = self.current(path)
        change.update(before_absent=current['kind'] == 'absent',
                      before_empty=current['kind'] == 'file' and not current['data'],
                      mode=current.get('mode', 0o600))
        after = settings_value(current, change)
        if after != current:
            self.operation({'path': str(path), 'type': 'client-settings', 'before': current,
                            'after': after, 'settings_changes': [change]})

    def set_block(self, path, entry, managed, origin):
        old = entry['block'] if entry else None
        self.setting(path, {'format': 'toml-section', 'before': old, 'after': managed,
                            'padding': origin['padding'], 'after_absent': managed is None and origin['absent']})
        if managed is not None:
            self.next['entries'][str(path)] = {'type': 'toml-section', 'block': managed, 'origin': origin}
        self.messages.append(f'{"OK" if old == managed else "UPDATE skill controls"} {path}')

    def configure_vinge(self, name, adapter, home, root, release, config):
        previous = self.next.get('vinge', {}).get(name)
        url = config.get('vinge_url', previous['url'] if previous else None)
        if url is None:
            if previous:
                self.remove_vinge(name, previous)
            return
        validate_vinge_url(url)
        if not adapter.get('vinge_mcp'):
            raise Conflict(f'{name}: adapter does not support Vinge MCP')
        path = destination(adapter, home, root)
        if previous and 'vinge_url' not in config and self.previous.get('homes', {}).get(name) == str(root):
            # Claude can select a different global file when only its environment changes.
            path = Path(previous['path'])
        if previous and Path(previous['path']) != path:
            self.remove_vinge(name, previous)
            previous = None
        owner = self.next['entries'].get(str(path))
        if owner and owner['type'] != 'toml-section':
            raise Conflict(f'{path}: overlaps another managed path')
        fmt = adapter['vinge_mcp']['format']
        current = self.current(path)
        text = settings_text(current)
        found = read_entry(fmt, text)
        old = previous['entry'] if previous else None
        if found != old:
            raise Conflict(f'{path}: Vinge entry is unowned or has been edited')
        new = desired(adapter, url, release)
        keep_empty = previous['keep_empty'] if previous else (
            fmt == 'json' and bool(text.strip()) and 'mcpServers' in json.loads(text))
        self.setting(path, {'format': fmt, 'before': old, 'after': new,
                            'after_absent': False, 'keep_empty': keep_empty})
        self.next.setdefault('vinge', {})[name] = {
            'path': str(path), 'format': fmt, 'url': url, 'entry': new,
            **self.settings_origin(path, current),
            'keep_empty': keep_empty}
        self.messages.append(f'{"OK" if old == new else "CONFIGURE"} {path}: Vinge MCP {url}')

    def remove_vinge(self, name, record):
        path = Path(record['path'])
        if read_entry(record['format'], settings_text(self.current(path))) != record['entry']:
            raise Conflict(f'{path}: locally modified Vinge entry')
        self.setting(path, {'format': record['format'], 'before': record['entry'], 'after': None,
                            'after_absent': record['created'], 'after_empty': record.get('empty_file', False),
                            'keep_empty': record['keep_empty']})
        del self.next['vinge'][name]
        if not self.next['vinge']:
            del self.next['vinge']
        self.messages.append(f'REMOVE Vinge MCP from {path}')

    def retire(self, path, target):
        path = Path(path)
        current = snapshot(path)
        key = str(path)
        entry = self.previous['entries'].get(key)
        if entry and entry['expected']['kind'] == 'absent' and current['kind'] == 'absent':
            return
        if current != {'kind': 'link', 'target': target}:
            raise Conflict(f'{path}: retirement requires the exact observed symlink target')
        after = {'kind': 'absent'}
        self.next['entries'][key] = {'type': 'file', 'expected': after, 'original': current}
        self.operations.append({'path': key, 'type': 'file', 'before': current, 'after': after})
        self.messages.append(f'RETIRE selected competing link {path} -> {target}')

    def add_permissions(self, path, rules):
        """Own only newly inserted rules; existing grants stay user-owned."""
        key = str(path)
        current = self.current(path)
        entry = self.next['entries'].get(key)
        if entry and (entry['type'] != 'json-permissions' or not matches(path, entry)):
            raise Conflict(f'{path}: locally modified managed permissions')
        data = permission_data(current)
        existing = data.get('permissions', {}).get('allow', [])
        added = [rule for rule in dict.fromkeys(rules) if rule not in existing]
        if not added:
            self.messages.append(f'OK {path}: read permissions already present')
            return
        data.setdefault('permissions', {}).setdefault('allow', []).extend(added)
        owned = (entry['rules'] if entry else []) + added
        value = permission_value(data, current.get('mode', 0o600))
        self.next['entries'][key] = {'type': 'json-permissions', 'rules': owned,
                                     'expected': value, 'original': entry['original'] if entry else current}
        self.operation({'path': key, 'type': 'json-permissions', 'before': current, 'after': value,
                        'before_rules': entry['rules'] if entry else [], 'after_rules': owned})
        self.messages.append(f'ALLOW READ {path}: ' + ', '.join(added))

    def attempt(self, callback):
        try:
            callback()
        except (Conflict, OSError, ValueError) as exc:
            self.conflicts.append(str(exc))


def verify_quiet_prompts(record, current):
    for change in record['changes']:
        expected = change['after']
        found = prompt_config.read(settings_text(current), change, expected)
        if not prompt_config.same_values(found, expected):
            raise Conflict(f'{record["path"]}: locally modified managed quiet-prompts setting')


def installation(source, home, state_dir, state, config, harnesses, repos, homes, plan=None):
    manifest = validate(source)
    files = pack(source, manifest)
    content_hash = digest(files)
    release = state_dir / 'releases' / content_hash
    plan = plan or Plan(state)
    if state.get('workflow_reset'):
        plan.next['workflow_reset'].setdefault('harnesses', list(state['harnesses']))
    # Check all owned content, including old release snapshots, before any update.
    for key, entry in state['entries'].items():
        def verify_owned(key=key, entry=entry):
            if not matches(Path(key), entry):
                raise Conflict(f'{key}: managed content drift')
        plan.attempt(verify_owned)
    for record in state.get('vinge', {}).values():
        def verify_vinge(record=record):
            if read_entry(record['format'], settings_text(snapshot(Path(record['path'])))) != record['entry']:
                raise Conflict(f'{record["path"]}: locally modified Vinge entry')
        plan.attempt(verify_vinge)
    for record in state.get('status_lines', {}).values():
        def verify_status_line(record=record):
            path = Path(record['path'])
            if status_config.read_values(record['format'], settings_text(snapshot(path)), record['keys']) != record['entry']:
                raise Conflict(f'{path}: locally modified managed status line')
        plan.attempt(verify_status_line)
    for record in state.get('quiet_prompts', {}).values():
        plan.attempt(lambda record=record: verify_quiet_prompts(record, snapshot(Path(record['path']))))
    selected = select_harnesses(source, manifest, harnesses, config, state)
    if not (harnesses or config.get('harnesses') or state['harnesses']):
        plan.messages.append('DETECTED installed clients: ' + ', '.join(selected))
    for name in selected:
        if name not in manifest['harnesses']:
            raise Conflict(f'unsupported harness {name}')
    migrations = {str(Path(m['path']).expanduser().absolute()): m for m in config.get('migrations', [])}
    allowed_migrations = set()
    for name in selected:
        a = read_json(source / 'adapters' / f'{name}.json')
        harness_home = harness_root(a, home, homes.get(name) or config.get('homes', {}).get(name))
        skill_dir = (home if a['skill_scope'] == 'user' else harness_home) / a['skill_directory']
        # Changing the declarative skill selection removes only formerly owned links.
        for key, entry in list(state['entries'].items()):
            p = Path(key)
            if p.parent == skill_dir and p.name not in manifest['skills'] and entry['expected']['kind'] == 'link':
                def drop(p=p, key=key, entry=entry):
                    if not matches(p, entry):
                        raise Conflict(f'{p}: drift blocks deselection')
                    current = snapshot(p)
                    after = {'kind': 'absent'} if state.get('workflow_reset') else entry['original']
                    plan.operation({'path': key, 'type': entry['type'], 'before': current, 'after': after})
                    if state.get('workflow_reset'):
                        plan.next['entries'][key]['expected'] = after
                    else:
                        del plan.next['entries'][key]
                    plan.messages.append(f'RETIRE deselected skill {p}' if state.get('workflow_reset') else f'RESTORE / REMOVE deselected skill {p}')
                plan.attempt(drop)
        executable = shutil.which(a['executable'])
        if not executable:
            plan.conflicts.append(f'{name}: not installed; follow {a["setup_url"]}; no automatic installation/authentication')
        else:
            result = subprocess.run([executable, '--version'], text=True, capture_output=True, timeout=15)
            if result.returncode:
                plan.conflicts.append(f'{name}: version probe failed')
            else:
                version = result.stdout.strip()
                plan.next.setdefault('harness_versions', {})[name] = version
                plan.messages.append(f'HARNESS {name}: {version}')
                found_match = re.search(r'\b([0-9]+)\.([0-9]+)\.([0-9]+)\b', version)
                verified_match = re.fullmatch(r'([0-9]+)\.([0-9]+)\.([0-9]+)', a['verified_version'])
                if not found_match or not verified_match:
                    plan.conflicts.append(f'{name}: adapter verified on {a["verified_version"]}, found {version}; re-verify and update adapter before applying')
                else:
                    found_tuple = tuple(int(part) for part in found_match.groups())
                    verified_tuple = tuple(int(part) for part in verified_match.groups())
                    if found_tuple < verified_tuple:
                        plan.conflicts.append(f'{name}: adapter verified on {a["verified_version"]}, found older {version}; upgrade client or re-verify before applying')
                    elif found_tuple[0] > verified_tuple[0]:
                        plan.conflicts.append(f'{name}: adapter verified on {a["verified_version"]}, found newer major {version}; re-verify and update adapter before applying')
                    elif found_tuple > verified_tuple:
                        plan.messages.append(f'NOTE {name}: adapter verified on {a["verified_version"]}, running newer {version} (same major; re-verify when convenient)')
        for shadow in a['shadow_files']:
            p = harness_home / shadow
            value = plan.current(p)
            if value['kind'] == 'link' or value['kind'] == 'file' and decode(value).strip():
                plan.conflicts.append(f'{p}: shadows persistent instructions; resolve explicitly')
        # Other native discovery directories may contain competing skill names.
        for alt_dir in alternate_skill_roots(a, harness_home):
            for p in named_collisions(alt_dir, manifest, excluded={Path(k).name for k, v in plan.overlay.items() if Path(k).parent == alt_dir and v['kind'] == 'absent'}):
                plan.conflicts.append(f'{p}: competing discovery location; resolve explicitly')
        for skill in manifest['competing_skills']:
            p = skill_dir / skill
            allowed_migrations.add(str(p))
            if plan.current(p)['kind'] != 'absent':
                m = migrations.get(str(p))
                if m and m.get('action') == 'retire':
                    plan.attempt(lambda p=p, m=m: plan.retire(p, m['target']))
                else:
                    plan.conflicts.append(f'{p}: competing workflow; review and explicitly retire this link')
        retired = {Path(k).name for k, v in plan.overlay.items() if Path(k).parent == skill_dir and v['kind'] == 'absent'}
        for p in named_collisions(skill_dir, manifest, excluded=set(manifest['skills']) | set(manifest['competing_skills']) | retired):
            plan.conflicts.append(f'{p}: duplicate skill metadata name or competing workflow')
        for skill in manifest['skills']:
            p = skill_dir / skill
            allowed_migrations.add(str(p))
            m = migrations.get(str(p))
            plan.attempt(lambda p=p, skill=skill, m=m: plan.add(p, {'kind': 'link', 'target': str(release / 'skills' / skill)},
                         migration=m['target'] if m and m.get('action') == 'replace' else None))
        from .context import context_root
        private_root = context_root(config.get('context_dir') or os.environ.get('AWB_CONTEXT_DIR') or state.get('context_dir'), home)
        plan.next['context_dir'] = str(private_root)
        rules = files['agreements/working.md'] + '\nShared model reference: ' + str(release / 'reference/models.md') + '\nWork-record policy: ' + str(release / 'reference/work-records.md') + '\nRead the work-record policy when starting existing tracked work, before planning adopted work, or when making a handoff.\n'
        rules += 'Private context directory: ' + str(private_root) + '\nRead its context/INDEX.md only for relevant personal facts and preferences. Missing context stays unknown.\nPrivate context tool: python3 -B ' + shlex.quote(str(release / 'runtime/awb-local.py')) + ' context\nUse --context-dir ' + shlex.quote(str(private_root)) + ' with private tools.\n'
        plan.attempt(lambda a=a, harness_home=harness_home, rules=rules: plan.add(harness_home / a['instruction_file'], None, 'section', section(rules)))
        plan.attempt(lambda: plan.configure_vinge(name, a, home, harness_home, release, config))
        if permissions := a.get('read_permissions'):
            grants = [f'read_file({home / directory})' for directory in permissions['user_directories']]
            plan.attempt(lambda permissions=permissions, grants=grants, harness_home=harness_home:
                         plan.add_permissions(harness_home / permissions['settings_file'], grants))
        plan.attempt(lambda: plan.configure_status_line(name, a, harness_home, release, config.get('status_line')))
        plan.attempt(lambda: plan.configure_quiet_prompts(name, a, harness_home, config.get('quiet_prompts')))
    for key in migrations:
        if key not in allowed_migrations:
            plan.conflicts.append(f'{key}: migration is outside the selected harness skill locations')
    selected_repos = repos if repos else config.get('repositories', [])
    repo_records = {r['path']: r for r in state['repositories']}
    for spec in selected_repos:
        spec = {'path': spec} if isinstance(spec, str) else spec
        path = require_repo(spec['path'])
        if spec.get('policy_conflicts'):
            plan.conflicts.append(f'{path}: unresolved policy conflicts: {spec["policy_conflicts"]}')
        facts = spec.get('facts', {})
        for key in facts:
            if key not in {'documentation', 'tracker', 'build', 'test', 'exceptions'}:
                raise Conflict(f'{path}: unsupported project fact {key}')
        data = json.dumps({'schema': 1, 'facts': facts}, indent=2) + '\n'
        plan.attempt(lambda path=path, data=data: plan.add(path / '.agent-workbench.json', file_value(data)))
        plan.attempt(lambda path=path: plan.add(path / 'AGENTS.md', None, 'section', section('Project context: read `.agent-workbench.json` for documentation locations, tracker, commands and explicit exceptions. Existing project instructions and explicit user direction take precedence over personal defaults.')))
        for name in selected:
            a = read_json(source / 'adapters' / f'{name}.json')
            for skill_location in a['project_skill_directories']:
                for p in named_collisions(path / skill_location, manifest):
                    plan.conflicts.append(f'{p}: project skill competes with personal discovery; keep a project exception or resolve names before installing')
            for shadow in a['project_shadow_files']:
                if (path / shadow).exists() or (path / shadow).is_symlink():
                    plan.conflicts.append(f'{path / shadow}: may shadow project integration')
            bridge = a['project_bridge']
            if bridge:
                p = path / bridge
                if p.is_symlink() and p.resolve() == (path / 'AGENTS.md').resolve():
                    plan.messages.append(f'USE existing compatibility symlink {p}')
                elif p.is_file() and re.search(r'^@(?:\./)?AGENTS\.md\s*$', p.read_text(), re.M) and str(p) not in state['entries']:
                    plan.messages.append(f'USE existing import {p}; unowned')
                else:
                    plan.attempt(lambda p=p: plan.add(p, None, 'section', section('@AGENTS.md')))
        repo_records[str(path)] = {'path': str(path), 'facts': facts}
        plan.messages.append(f'REVIEW {path}: policy stays local; no automatic migration of existing plans/issues')
    for rel, data in files.items():
        plan.attempt(lambda rel=rel, data=data: plan.add(release / rel, file_value(data)))
    revision = subprocess.run(['git', '-C', str(source), 'rev-parse', 'HEAD'], capture_output=True, text=True, timeout=10)
    plan.next.update(source_revision=revision.stdout.strip() if not revision.returncode else None,
                     harnesses=list(dict.fromkeys(state['harnesses'] + selected)),
                     repositories=list(repo_records.values()), source=str(source),
                     version=manifest['version'], content_hash=content_hash)
    return plan


def removal(state):
    from .storage import inverse
    plan = Plan(state)
    for name, record in state.get('quiet_prompts', {}).items():
        plan.attempt(lambda: plan.remove_quiet_prompts(name, record))
    for name, record in state.get('vinge', {}).items():
        plan.attempt(lambda: plan.remove_vinge(name, record))
    for name, record in state.get('status_lines', {}).items():
        plan.attempt(lambda: plan.remove_status_line(name, record))
    for key, entry in reversed(list(state['entries'].items())):
        def remove(key=key, entry=entry):
            p = Path(key)
            if not matches(p, entry):
                raise Conflict(f'{p}: drift blocks uninstall')
            if entry['type'] == 'toml-section':
                plan.set_block(p, entry, None, entry['origin'])
                return
            current = plan.current(p) if entry['type'] == 'json-permissions' else snapshot(p, tree=True)
            op = {'path': key, 'type': entry['type'], 'before': entry['original'], 'after': entry['expected']}
            if entry['type'] == 'json-permissions':
                baseline = permission_data(entry['original'])
                baseline.setdefault('permissions', {}).setdefault('allow', []).extend(entry['rules'])
                op.update(before_rules=[], after_rules=entry['rules'],
                          after=permission_value(baseline, entry['original'].get('mode', 0o600)))
            if entry['type'] in SECTION_TYPES:
                original_text = decode(entry['original']) if entry['original']['kind'] == 'file' else ''
                op.update(before_block=block(original_text, entry['type']), after_block=entry['block'])
                # Compare against the initial file plus the current owned block, not
                # an update snapshot that may already include subsequent user edits.
                baseline = '' if entry['type'] == 'reset-section' else original_text
                op['after'] = file_value(replace_block(baseline, block(baseline, entry['type']), entry['block']),
                                         entry['original'].get('mode', 0o644))
            from .storage import restore_permissions
            after = restore_permissions(op, current) if entry['type'] == 'json-permissions' else inverse(op)
            if after != current:
                change = {'path': key, 'type': entry['type'], 'before': current, 'after': after}
                if current['kind'] == 'tree' or after['kind'] == 'tree':
                    change['type'] = 'tree'
                if entry['type'] in SECTION_TYPES:
                    change.update(before_block=entry['block'], after_block=block(decode(after), entry['type']) if after['kind'] == 'file' else None)
                if entry['type'] == 'json-permissions':
                    change.update(before_rules=entry['rules'], after_rules=[])
                plan.operation(change)
                plan.messages.append(f'RESTORE / REMOVE {p}')
        plan.attempt(remove)
    plan.next = empty_state()
    return plan
