"""Render the documented Claude Code status-line payload on one row."""

import json
import os
import subprocess
import sys

data = json.load(sys.stdin)
parts = []
model = (data.get('model') or {}).get('display_name')
effort = (data.get('effort') or {}).get('level')
if model:
    parts.append(f'{model} ({effort})' if effort else model)
cwd = (data.get('workspace') or {}).get('current_dir') or data.get('cwd')
if cwd:
    parts.append(os.path.basename(cwd.rstrip('/')) or '/')
remaining = (data.get('context_window') or {}).get('remaining_percentage')
if isinstance(remaining, (int, float)):
    parts.append(f'{remaining:.0f}% context left')
limits = data.get('rate_limits') or {}
for key, label in [('five_hour', '5h'), ('seven_day', 'weekly'), ('spend_limit', 'spend')]:
    used = (limits.get(key) or {}).get('used_percentage')
    if isinstance(used, (int, float)):
        parts.append(f'{label}: {used:.0f}% used')
if cwd:
    try:
        result = subprocess.run(['git', '-C', cwd, 'branch', '--show-current'],
                                capture_output=True, text=True, timeout=2, check=False)
        branch = result.stdout.strip()
        if branch:
            parts.append(branch)
    except (OSError, subprocess.TimeoutExpired):
        pass
print(' | '.join(''.join(char if char.isprintable() else ' ' for char in part)
                 for part in parts))
