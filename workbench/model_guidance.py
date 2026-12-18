"""Refresh benchmark evidence without changing verified launch settings.

Run with ``python3 -m workbench.model_guidance --help``. Standard library only.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timedelta, timezone
import difflib
import hashlib
from html import escape
from html.parser import HTMLParser
import json
import math
from pathlib import Path
import re
import sys
import urllib.error
import urllib.request

from .context import context_root, outside_git, private_path, write_private


BASE = 'https://artificialanalysis.ai'
MODELS_URL = BASE + '/models'
LEADERBOARD_URL = BASE + '/leaderboards/models'
START = '<!-- artificial-analysis:begin -->'
END = '<!-- artificial-analysis:end -->'
PROVIDERS = ('OpenAI', 'Anthropic', 'Google')
SLUG = re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]*\Z')
USER_AGENT = 'agent-workbench-model-guidance/1.0'
PUBLIC_MODEL_FIELDS = (
    'id', 'slug', 'name', 'creator', 'release', 'release_date',
    'deprecated', 'open_weights', 'parameters_billion',
    'active_parameters_billion', 'intelligence', 'estimated_score',
    'omniscience', 'omniscience_accuracy', 'hallucination_rate',
    'context_tokens', 'cost_per_task', 'input_price', 'output_price',
    'weights_url', 'license',
)
COMMIT_SHA = re.compile(r'[0-9a-f]{7,40}\Z')
CATALOG_DATE_LINE = re.compile(r'^Catalog checked \d{4}-\d{2}-\d{2}\.', re.M)


class RefreshError(ValueError):
    """Source data cannot safely replace the current evidence."""


class Scripts(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.active = False
        self.current = []
        self.scripts = []

    def handle_starttag(self, tag, attrs):
        if tag == 'script':
            self.active = True
            self.current = []

    def handle_data(self, data):
        if self.active:
            self.current.append(data)

    def handle_endtag(self, tag):
        if tag == 'script' and self.active:
            self.scripts.append(''.join(self.current))
            self.active = False


def is_concrete_model(value):
    if not isinstance(value, dict) or not {'name', 'isOpenWeights'} <= value.keys():
        return False
    if isinstance(value.get('slug'), str):
        return True
    release = value.get('release')
    return isinstance(value.get('id'), str) and isinstance(release, dict) and isinstance(release.get('slug'), str)


def page_records(html):
    """Read public server-rendered records; never execute page JavaScript."""
    parser = Scripts()
    parser.feed(html)
    chunks = []
    for script in parser.scripts:
        match = re.fullmatch(r'\s*self\.__next_f\.push\((.*)\);?\s*', script, re.S)
        if not match:
            continue
        try:
            frame = json.loads(match[1])
        except ValueError as exc:
            raise RefreshError('Artificial Analysis changed its page data encoding') from exc
        if isinstance(frame, list) and len(frame) > 1 and frame[0] == 1 and isinstance(frame[1], str):
            chunks.append(frame[1])
    stream = ''.join(chunks)
    records = {}
    decoder = json.JSONDecoder()
    for match in re.finditer(r'"(initialModels|models|currentModel)"\s*:\s*(?=[\[{])', stream):
        try:
            values, _ = decoder.raw_decode(stream[match.end():])
        except ValueError as exc:
            raise RefreshError('Artificial Analysis returned incomplete model data') from exc
        if match[1] == 'currentModel':
            values = [values]
        # React may reference objects serialized elsewhere on this same public page.
        # Read their concrete model objects, without evaluating JS or following paths.
        concrete = [v for v in values if is_concrete_model(v)]
        if not concrete and match[1] == 'initialModels' and not all(isinstance(v, str) and v.startswith('$') for v in values):
            raise RefreshError('Artificial Analysis returned an invalid model list')
        for model in concrete:
            key = model.get('slug') or model['id']
            records[key] = {**records.get(key, {}), **model}
    if not records:
        raise RefreshError('No public model records found; page format may have changed')
    return list(records.values())


def number(value):
    if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value >= 0:
        return value
    return None


def bounded_number(value, low, high):
    if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and low <= value <= high:
        return value
    return None


def record_key(model):
    return model.get('id') or model['slug']


def normalize(raw):
    if not isinstance(raw, dict):
        raise RefreshError('Model record must be an object')
    release = raw.get('release') or {}
    if not isinstance(release, dict):
        raise RefreshError(f'Invalid release metadata for {raw.get("slug") or raw.get("id")}')
    release_slug = release.get('slug')
    if release_slug is not None and (not isinstance(release_slug, str) or not SLUG.fullmatch(release_slug)):
        raise RefreshError(f'Invalid release slug for {raw.get("slug") or raw.get("id")}')
    slug = raw.get('slug')
    model_id = raw.get('id')
    if slug is None:
        if not isinstance(model_id, str) or not SLUG.fullmatch(model_id) or not release_slug:
            raise RefreshError('Model record is missing a valid slug, name or creator')
        slug = model_id
    elif not isinstance(slug, str) or not SLUG.fullmatch(slug):
        raise RefreshError('Model record is missing a valid slug, name or creator')
    name = raw.get('name')
    creator_info = raw.get('creator') or {}
    if not isinstance(creator_info, dict):
        raise RefreshError('Model creator must be an object')
    creator = creator_info.get('name') or raw.get('modelCreatorName')
    if not isinstance(name, str) or not name.strip() or not isinstance(creator, str):
        raise RefreshError('Model record is missing a valid slug, name or creator')
    release_date = raw.get('releaseDate')
    if release_date is not None:
        try:
            date.fromisoformat(release_date)
        except (TypeError, ValueError) as exc:
            raise RefreshError(f'Invalid release date for {slug}') from exc
    cost_per_task = raw.get('intelligenceIndexCostPerTask')
    if isinstance(cost_per_task, dict):
        cost_per_task = (cost_per_task.get('cost') or {}).get('total')
    return {
        'id': model_id, 'slug': slug, 'name': name, 'creator': creator,
        'release': release_slug or slug, 'release_date': release_date,
        'deprecated': raw.get('deprecated') is True,
        'open_weights': raw.get('isOpenWeights') is True,
        'parameters_billion': number(raw.get('parameters')),
        'active_parameters_billion': number(raw.get('inferenceParametersActiveBillions')),
        'intelligence': number(raw.get('intelligenceIndex')),
        'estimated_score': raw.get('intelligenceIndexIsEstimated') is True,
        'omniscience': bounded_number(raw.get('omniscience'), -100, 100),
        'omniscience_accuracy': bounded_number(raw.get('omniscienceAccuracy'), 0, 1),
        'hallucination_rate': bounded_number(raw.get('omniscienceHallucinationRate'), 0, 1),
        'context_tokens': number(raw.get('contextWindowTokens')),
        'cost_per_task': number(cost_per_task),
        'input_price': number(raw.get('price1mInputTokens')),
        'output_price': number(raw.get('price1mOutputTokens')),
        'weights_url': raw.get('modelWeightsSourceUrl'),
        'license': raw.get('licenseName'),
    }


def read_json(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        raise RefreshError(f'Cannot read JSON from {path}: {exc}') from exc


def atomic_write(path, content):
    write_private(path, content)


def fetch_page(url, timeout):
    request = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            content = response.read(16 * 1024 * 1024 + 1)
    except urllib.error.HTTPError as exc:
        raise RefreshError(f'{url}: HTTP {exc.code}') from exc
    except (OSError, urllib.error.URLError) as exc:
        raise RefreshError(f'{url}: {exc}') from exc
    if len(content) > 16 * 1024 * 1024:
        raise RefreshError(f'{url}: page exceeds 16 MiB limit')
    try:
        return page_records(content.decode('utf-8'))
    except UnicodeError as exc:
        raise RefreshError(f'{url}: page is not UTF-8') from exc


def in_scope(model):
    return not model['deprecated'] and (model['creator'] in PROVIDERS or model['open_weights'])


def validate_coverage(models):
    if not models:
        raise RefreshError('Catalog is empty')
    creators = {m['creator'] for m in models if not m['deprecated'] and not m['open_weights']}
    missing = set(PROVIDERS) - creators
    if missing or not any(m['open_weights'] and not m['deprecated'] for m in models):
        raise RefreshError('Incomplete catalog: require OpenAI, Anthropic, Google and open weights')
    if len({m['slug'] for m in models}) != len(models):
        raise RefreshError('Catalog has duplicate model slugs')


def validate_model(m):
    if not isinstance(m, dict) or not isinstance(m.get('slug'), str) or not SLUG.fullmatch(m['slug']):
        raise ValueError('invalid cached model')
    for field in ('name', 'creator', 'release'):
        if not isinstance(m[field], str):
            raise ValueError(f'invalid {field}')
    for field in ('open_weights', 'deprecated', 'estimated_score'):
        if type(m[field]) is not bool:
            raise ValueError(f'invalid {field}')
    for field in ('parameters_billion', 'intelligence', 'cost_per_task', 'context_tokens', 'input_price', 'output_price'):
        if m[field] is not None and number(m[field]) is None:
            raise ValueError(f'invalid {field}')
    if m.get('active_parameters_billion') is not None and number(m['active_parameters_billion']) is None:
        raise ValueError('invalid active_parameters_billion')
    if m.get('omniscience') is not None and bounded_number(m['omniscience'], -100, 100) is None:
        raise ValueError('invalid omniscience')
    for field in ('omniscience_accuracy', 'hallucination_rate'):
        if m.get(field) is not None and bounded_number(m[field], 0, 1) is None:
            raise ValueError(f'invalid {field}')
    for field in ('id', 'weights_url', 'license'):
        if m.get(field) is not None and not isinstance(m[field], str):
            raise ValueError(f'invalid {field}')
    if m['release_date'] is not None:
        date.fromisoformat(m['release_date'])


def load_snapshot(path):
    snapshot = read_json(path)
    if not isinstance(snapshot, dict) or type(snapshot.get('schema')) is not int or snapshot.get('schema') != 1 or snapshot.get('source') != MODELS_URL:
        raise RefreshError('Unrecognized Artificial Analysis cache schema or source')
    try:
        fetched = datetime.fromisoformat(snapshot['fetched_at'])
        if fetched.tzinfo is None:
            raise ValueError('timestamp needs timezone')
        models = snapshot['models']
        if not isinstance(models, list):
            raise ValueError('models must be a list')
        for m in models:
            validate_model(m)
        validate_coverage(models)
    except (KeyError, TypeError, ValueError) as exc:
        raise RefreshError(f'Invalid Artificial Analysis cache: {exc}') from exc
    return snapshot


def sanitize_snapshot(snapshot):
    """Validate and keep strictly public benchmark fields for publication."""
    if not isinstance(snapshot, dict) or type(snapshot.get('schema')) is not int or snapshot.get('schema') != 1 or snapshot.get('source') != MODELS_URL:
        raise RefreshError('Unrecognized Artificial Analysis snapshot schema or source')
    if snapshot.get('complete') is not True:
        raise RefreshError('Snapshot is incomplete; refusing to publish public guidance')
    try:
        fetched = datetime.fromisoformat(snapshot['fetched_at'])
        if fetched.tzinfo is None:
            raise ValueError('timestamp needs timezone')
        models = snapshot['models']
        if not isinstance(models, list):
            raise ValueError('models must be a list')
        clean_models = []
        for m in models:
            validate_model(m)
            clean_models.append({field: m.get(field) for field in PUBLIC_MODEL_FIELDS})
        clean_models.sort(key=lambda m: m['slug'])
        validate_coverage(clean_models)
    except (KeyError, TypeError, ValueError) as exc:
        raise RefreshError(f'Invalid Artificial Analysis snapshot: {exc}') from exc
    return {
        'schema': 1,
        'source': MODELS_URL,
        'fetched_at': snapshot['fetched_at'],
        'complete': True,
        'models': clean_models,
    }


def refresh(cache, timeout=30, workers=4, detail_max_age=24, fetch=fetch_page, progress=None):
    now = datetime.now(timezone.utc)
    old = load_snapshot(cache) if cache.exists() else {'models': []}
    cached = {record_key(m): m for m in old['models']}
    cached_by_slug = {m['slug']: m for m in old['models']}
    # Both source pages are fetched on every online run. Detail metadata is cached.
    summary = {record_key(m): m for m in map(normalize, fetch(LEADERBOARD_URL, timeout))}
    def detail_model(raw):
        if not {'slug', 'parameters', 'releaseDate', 'isOpenWeights', 'intelligenceIndex'} <= raw.keys():
            raise RefreshError('Model detail schema changed; expected slug, size, date, weights and score fields')
        return normalize(raw)

    featured_list = list(map(detail_model, fetch(MODELS_URL, timeout)))
    featured = {record_key(m): m for m in featured_list}
    featured_by_slug = {m['slug']: m for m in featured_list}
    validate_coverage(list(summary.values()))
    if len(summary) < len(cached) / 2:
        raise RefreshError('Catalog shrank by more than half; inspect source coverage before replacing the cache')
    result = dict(summary)
    pending = []
    cutoff = now - timedelta(hours=detail_max_age)
    for key, model in summary.items():
        previous = featured.get(key) or featured_by_slug.get(model['slug']) or cached.get(key) or cached_by_slug.get(model['slug'])
        if not in_scope(model):
            if previous and model['slug'] == model.get('id') and previous.get('slug'):
                result[key] = {**model, 'slug': previous['slug']}
            continue
        checked = previous.get('detail_checked_at') if previous else None
        try:
            fresh = checked is not None and 'hallucination_rate' in previous and datetime.fromisoformat(checked) >= cutoff
        except (TypeError, ValueError):
            fresh = False
        if key in featured or model['slug'] in featured_by_slug:
            previous['detail_checked_at'] = now.isoformat()
            fresh = True
        if fresh:
            # The catalog's fresh scores/prices take precedence over cached detail metadata.
            overrides = {field: model[field] for field in (
                'intelligence', 'estimated_score', 'input_price', 'output_price',
                'context_tokens', 'deprecated', 'open_weights')}
            for field in ('omniscience', 'cost_per_task'):
                if model[field] is not None:
                    overrides[field] = model[field]
            result[key] = {**previous, **overrides}
        else:
            pending.append(key)
    pending_set = set(pending)
    by_release = {}
    for key in pending:
        by_release.setdefault(summary[key]['release'], []).append(key)
    remaining_releases = list(by_release)
    if progress:
        progress(f'{len(summary)} catalog records; fetching {len(remaining_releases)} release detail pages for {len(pending)} models ({workers} workers)')
    errors = {}
    fetched_pages = 0
    with ThreadPoolExecutor(max_workers=workers) as executor:
        while remaining_releases:
            batch, remaining_releases = remaining_releases[:workers], remaining_releases[workers:]
            jobs = {executor.submit(fetch, MODELS_URL + '/' + rel, timeout): rel for rel in batch}
            for job in as_completed(jobs):
                rel = jobs[job]
                fetched_pages += 1
                try:
                    details_list = list(map(detail_model, job.result()))
                    details = {record_key(m): m for m in details_list}
                    # Detail pages return all variants of a release and embed featured models.
                    # Reuse every returned record rather than fetching a separate page for each variant.
                    for dkey, model in details.items():
                        if dkey in pending_set:
                            model['detail_checked_at'] = now.isoformat()
                            result[dkey] = model
                            errors.pop(dkey, None)
                    for m in details_list:
                        if m['slug'] in pending_set and 'detail_checked_at' not in result[m['slug']]:
                            m['detail_checked_at'] = now.isoformat()
                            result[m['slug']] = m
                            errors.pop(m['slug'], None)
                    for key in by_release[rel]:
                        if 'detail_checked_at' not in result[key]:
                            errors[key] = f'Detail page {rel} does not contain {summary[key]["name"]}'
                except (RefreshError, OSError, ValueError, TypeError, KeyError) as exc:
                    for key in by_release[rel]:
                        if 'detail_checked_at' not in result[key]:
                            errors[key] = str(exc)
            remaining_releases = [rel for rel in remaining_releases if any('detail_checked_at' not in result[k] for k in by_release[rel])]
            if progress:
                unresolved = sum(1 for k in pending if 'detail_checked_at' not in result[k])
                progress(f'Fetched {fetched_pages} detail pages; {unresolved} models still need metadata')
    # Save successful detail fetches for a retry, but never replace guidance after a failed fetch.
    snapshot = {'schema': 1, 'source': MODELS_URL, 'fetched_at': now.isoformat(),
                'complete': not errors, 'models': sorted(result.values(), key=lambda m: m['slug'])}
    atomic_write(cache, json.dumps(snapshot, indent=2, ensure_ascii=False) + '\n')
    if errors:
        raise RefreshError(f'{len(errors)} detail page(s) failed; guidance unchanged. Retry to reuse cached successes.\n' + '\n'.join(f'{key}: {error}' for key, error in list(errors.items())[:10]))
    return snapshot


def load_hardware(path):
    config = read_json(path)
    if not isinstance(config, dict) or config.get('schema') != 1 or not isinstance(config.get('machines'), list):
        raise RefreshError('Hardware file needs schema: 1 and a machines list')
    machines = config['machines']
    names = set()
    for m in machines:
        if not isinstance(m, dict) or not isinstance(m.get('name'), str) or not m['name'].strip() or m['name'] in names:
            raise RefreshError('Each machine needs a unique name')
        names.add(m['name'])
        memory, reserve = m.get('memory_gib'), m.get('reserve_gib', 8)
        if memory is not None and (number(memory) is None or memory <= 0):
            raise RefreshError(f'{m["name"]}: memory_gib must be positive or null')
        if number(reserve) is None or (memory is not None and reserve >= memory):
            raise RefreshError(f'{m["name"]}: reserve_gib must be nonnegative and below memory_gib')
        m['reserve_gib'] = reserve
        if not isinstance(m.get('description', ''), str):
            raise RefreshError(f'{m["name"]}: description must be text')
    return machines


def weight_gib(parameters_billion, bits):
    """Total weights, including a 15% allowance for quantization metadata."""
    return parameters_billion * 1_000_000_000 * bits / 8 * 1.15 / (1024 ** 3)


def local_machines(model, machines, bits):
    params = model['parameters_billion']
    if not model['open_weights'] or params is None or params <= 0:
        return []
    needed = weight_gib(params, bits)
    return [m['name'] for m in machines if m.get('memory_gib') is not None and needed <= m['memory_gib'] - m['reserve_gib']]


def cell(value):
    return escape(str(value), quote=False).replace('|', '&#124;').replace('[', '&#91;').replace(']', '&#93;').replace('`', '&#96;').replace('\n', ' ').replace('\r', ' ')


def metric(value, places=1):
    return '—' if value is None else f'{value:,.{places}f}'


def percent(value, places=1):
    return '—' if value is None else f'{value * 100:,.{places}f}%'


def model_link(model):
    return f'[{cell(model["name"])}]({MODELS_URL}/{model["slug"]})'


def rank(model):
    return (model['intelligence'] is not None, model['intelligence'] or 0, model['release_date'] or '', model['slug'])


def families(models):
    selected = {}
    for model in models:
        key = (model['creator'], model['release'])
        if key not in selected or rank(model) > rank(selected[key]):
            selected[key] = model
    return list(selected.values())


def hosted_candidate_rows(models):
    rows = []
    for provider in PROVIDERS:
        candidates = families([m for m in models if m['creator'] == provider and not m['open_weights']])
        dated = sorted(candidates, key=lambda m: (m['release_date'] or '', m['slug']), reverse=True)
        chosen = dated[:5]
        strongest = max(candidates, key=rank)
        if strongest not in chosen:
            chosen.append(strongest)
        for m in chosen:
            score = metric(m['intelligence']) + ('*' if m['estimated_score'] else '')
            prices = metric(m['input_price'], 2) + ' / ' + metric(m['output_price'], 2)
            rows.append(
                f'| {provider} | {model_link(m)} | {m["release_date"] or "Unknown"} | {score} | '
                f'{metric(m.get("omniscience"))} | {percent(m.get("hallucination_rate"))} | {metric(m["cost_per_task"], 3)} | {prices} |'
            )
    return rows


def render(snapshot, machines, bits=8):
    if snapshot.get('complete') is not True:
        raise RefreshError('Snapshot is incomplete; run an online refresh before updating guidance')
    models = [m for m in snapshot['models'] if in_scope(m)]
    validate_coverage(models)
    day = datetime.fromisoformat(snapshot['fetched_at']).date().isoformat()
    lines = [START, '## Current model evidence', '',
             f'Catalog checked {day}. Source: [Artificial Analysis]({MODELS_URL}) and its [public leaderboard]({LEADERBOARD_URL}). '
             f'This snapshot covers {len(snapshot["models"])} public leaderboard records, including {len(models)} current records from OpenAI, Anthropic, Google or open-weight creators. '
             'Models absent from that catalog are outside this snapshot.', '',
             'Use these candidates when choosing a provider or testing a local model. The Intelligence Index measures broad benchmark performance; '
             'it does not establish coding-agent reliability, client support or account access. '
             'AA-Omniscience (-100 to 100, higher is better) and Hallucination rate (lower is better; wrong guesses on knowledge gaps instead of abstaining) '
             'measure factual reliability—weigh them alongside Intelligence Index when a task relies on recall, research, spec verification, or prose accuracy rather than compiler or test checks. '
             'Evaluated settings in model names are benchmark variants, not verified launch identifiers or supported effort settings. '
             'Keep your verified client pairs and session preferences in `context/models.json` until launch evidence and task results justify changing them.', '',
             '### Hosted provider candidates', '',
             'Each provider lists its five most recent dated releases, plus its strongest evaluated release when older. '
             'Each release uses its highest-scoring evaluated variant; missing scores remain unknown. Dates are release dates from Artificial Analysis, '
             'so a newer release can have a lower score. Estimated scores are marked with an asterisk.', '',
             '| Provider | Evaluated model | Released | Intelligence Index | AA-Omniscience | Hallucination rate | Benchmark USD/task | Input / output USD per M tokens |',
             '|---|---|---|---:|---:|---:|---:|---:|']
    lines.extend(hosted_candidate_rows(models))
    lines += ['', 'API benchmark prices are comparison evidence. They do not estimate subscription usage or authorize paid inference. '
              'Compare the same benchmark setting when assessing a price/quality tradeoff; similarly named effort levels across providers are not equivalent.', '',
              '### Local model candidates', '',
              f'Estimates assume {bits}-bit weights plus 15% for quantization metadata, using **total** parameters, including inactive mixture-of-experts weights. '
              'Each machine also reserves memory for its runtime and context cache. These are memory candidates: '
              'confirm an available quantization, license, runtime support, context length and acceptable measured speed before recommending a model for work. '
              'Hosted throughput and benchmark scores do not measure either machine. CPU offload and pooling memory across machines are outside this estimate.', '',
              '| Machine | Inference memory GiB | Reserved GiB | Weight budget GiB | Profile |',
              '|---|---:|---:|---:|---|']
    for m in machines:
        memory = m.get('memory_gib')
        lines.append(f'| {cell(m["name"])} | {metric(memory)} | {metric(m["reserve_gib"])} | {metric(None if memory is None else memory - m["reserve_gib"])} | {cell(m.get("description", ""))} |')
    if not machines:
        lines += ['', 'No machine profiles configured. Add a local hardware file to estimate candidates.']
    unknown = [m['name'] for m in machines if m.get('memory_gib') is None]
    if unknown:
        lines += ['', 'Memory capacity is unknown for ' + ', '.join(map(cell, unknown)) + '; no compatibility is inferred for these machines.']
    local = families([m for m in models if local_machines(m, machines, bits)])
    local.sort(key=rank, reverse=True)
    lines += ['', f'{len(local)} release(s) meet at least one configured memory budget at {bits} bits. '
              'One evaluated variant is shown per release, ordered by Intelligence Index; unscored models follow scored models.', '',
              '| Evaluated model | Creator | Total B params | Estimated weights GiB | Memory candidate on | Intelligence Index | AA-Omniscience | Hallucination rate |',
              '|---|---|---:|---:|---|---:|---:|---:|']
    for m in local:
        score = metric(m['intelligence']) + ('*' if m['estimated_score'] else '')
        lines.append(
            f'| {model_link(m)} | {cell(m["creator"])} | {metric(m["parameters_billion"])} | '
            f'{metric(weight_gib(m["parameters_billion"], bits))} | {", ".join(map(cell, local_machines(m, machines, bits)))} | '
            f'{score} | {metric(m.get("omniscience"))} | {percent(m.get("hallucination_rate"))} |'
        )
    unknown_size = families([m for m in models if m['open_weights'] and not m['parameters_billion']])
    if unknown_size:
        lines += ['', 'Open-weight releases with unknown total parameter counts were not classified: ' + ', '.join(model_link(m) for m in sorted(unknown_size, key=lambda m: m['name'])) + '.']
    lines += ['', 'Refresh with `python3 -m workbench.model_guidance`; see `docs/model-guidance.md` in the source checkout. '
              'This private report contains local recommendations; do not copy it into shared repositories. Refreshing never changes client defaults.', END]
    return '\n'.join(lines)


def _render_public_clean(clean):
    models = [m for m in clean['models'] if in_scope(m)]
    day = datetime.fromisoformat(clean['fetched_at']).date().isoformat()
    lines = [START, '## Public model evidence', '',
             f'Catalog checked {day}. Source: [Artificial Analysis]({MODELS_URL}) and its [public leaderboard]({LEADERBOARD_URL}). '
             f'This sanitized public snapshot covers {len(clean["models"])} public leaderboard records, including {len(models)} current records from OpenAI, Anthropic, Google or open-weight creators. '
             'Models absent from that catalog are outside this snapshot.', '',
             'Only public benchmark evidence is included here. Personal hardware profiles, provider accounts, subscriptions, and quota preferences remain private and outside Git. '
             'The Intelligence Index measures broad benchmark performance; it does not establish coding-agent reliability, client support or account access. '
             'AA-Omniscience (-100 to 100, higher is better) and Hallucination rate (lower is better; wrong guesses on knowledge gaps instead of abstaining) '
             'measure factual reliability—weigh them alongside Intelligence Index when a task relies on recall, research, spec verification, or prose accuracy rather than compiler or test checks. '
             'Evaluated settings in model names are benchmark variants, not verified launch identifiers or supported effort settings.', '',
             '### Hosted provider candidates', '',
             'Each provider lists its five most recent dated releases, plus its strongest evaluated release when older. '
             'Each release uses its highest-scoring evaluated variant; missing scores remain unknown. Dates are release dates from Artificial Analysis, '
             'so a newer release can have a lower score. Estimated scores are marked with an asterisk.', '',
             '| Provider | Evaluated model | Released | Intelligence Index | AA-Omniscience | Hallucination rate | Benchmark USD/task | Input / output USD per M tokens |',
             '|---|---|---|---:|---:|---:|---:|---:|']
    lines.extend(hosted_candidate_rows(models))
    open_weight = families([m for m in models if m['open_weights']])
    open_weight.sort(key=rank, reverse=True)
    lines += ['', 'API benchmark prices are comparison evidence. They do not estimate subscription usage or authorize paid inference. '
              'Compare the same benchmark setting when assessing a price/quality tradeoff; similarly named effort levels across providers are not equivalent.', '',
              '### Open-weight model candidates', '',
              f'{len(open_weight)} current open-weight release(s), one highest-scoring evaluated variant per release, ordered by Intelligence Index; unscored models follow scored models. '
              'No hardware profile is applied in this public snapshot; combine with a private profile locally to estimate weight memory.', '',
              '| Evaluated model | Creator | Total B params | Active B params | Intelligence Index | AA-Omniscience | Hallucination rate | License |',
              '|---|---|---:|---:|---:|---:|---:|---|']
    for m in open_weight:
        score = metric(m['intelligence']) + ('*' if m['estimated_score'] else '')
        license_name = cell(m['license']) if m.get('license') else '—'
        lines.append(
            f'| {model_link(m)} | {cell(m["creator"])} | {metric(m["parameters_billion"])} | '
            f'{metric(m.get("active_parameters_billion"))} | {score} | {metric(m.get("omniscience"))} | '
            f'{percent(m.get("hallucination_rate"))} | {license_name} |'
        )
    unknown_size = families([m for m in models if m['open_weights'] and m['parameters_billion'] is None])
    if unknown_size:
        lines += ['', 'Open-weight releases with unknown total parameter counts: ' + ', '.join(model_link(m) for m in sorted(unknown_size, key=lambda m: m['name'])) + '.']
    lines += ['', 'See `docs/model-guidance.md` on `main` for how to combine this public snapshot with a private local profile. '
              'Benchmark evidence never changes client defaults automatically.', END]
    return '\n'.join(lines)


def render_public(snapshot):
    return _render_public_clean(sanitize_snapshot(snapshot))


def build_public_export(snapshot, rubric_text=None, source_commit=None):
    """Build sanitized public export files and normalized content digest in memory."""
    clean = sanitize_snapshot(snapshot)
    if source_commit is not None and (not isinstance(source_commit, str) or not COMMIT_SHA.fullmatch(source_commit)):
        raise RefreshError('Source commit must be a lowercase hexadecimal Git SHA')
    guidance_md = '# Public model guidance\n\n' + _render_public_clean(clean) + '\n'
    files = {
        'snapshot.json': json.dumps(clean, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + '\n',
        'model-guidance.md': guidance_md,
    }
    if rubric_text is not None:
        if not isinstance(rubric_text, str) or not rubric_text.strip():
            raise RefreshError('Rubric text must be nonempty')
        files['models.md'] = rubric_text.rstrip('\n') + '\n'
    normalized_guidance = CATALOG_DATE_LINE.sub('Catalog checked <date>.', guidance_md, count=1)
    digest_payload = {
        'schema': 1,
        'source': clean['source'],
        'complete': clean['complete'],
        'models': clean['models'],
        'guidance_markdown': normalized_guidance,
        'rubric': files.get('models.md'),
    }
    digest_bytes = json.dumps(
        digest_payload, sort_keys=True, separators=(',', ':'),
        ensure_ascii=False, allow_nan=False,
    ).encode('utf-8')
    content_digest = 'sha256:' + hashlib.sha256(digest_bytes).hexdigest()
    catalog_date = datetime.fromisoformat(clean['fetched_at']).date().isoformat()
    metadata = {
        'schema': 1,
        'source': clean['source'],
        'source_commit': source_commit,
        'fetched_at': clean['fetched_at'],
        'catalog_date': catalog_date,
        'content_digest': content_digest,
        'model_count': len(clean['models']),
        'in_scope_count': sum(1 for m in clean['models'] if in_scope(m)),
        'files': sorted(files),
    }
    files['metadata.json'] = json.dumps(metadata, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + '\n'
    return files, metadata


def export_public(snapshot, export_dir, rubric_text=None, source_commit=None):
    """Validate and atomically write sanitized public artifacts outside Git (metadata last)."""
    export_dir = outside_git(export_dir)
    if export_dir.exists() and not export_dir.is_dir():
        raise RefreshError('Public export destination must be a directory')
    files, metadata = build_public_export(snapshot, rubric_text=rubric_text, source_commit=source_commit)
    for name in sorted(name for name in files if name != 'metadata.json'):
        atomic_write(export_dir / name, files[name])
    atomic_write(export_dir / 'metadata.json', files['metadata.json'])
    return metadata


def replace_section(before, section):
    if START not in before and END not in before:
        return before.rstrip() + '\n\n' + section + '\n'
    if before.count(START) != 1 or before.count(END) != 1 or before.index(START) >= before.index(END):
        raise RefreshError('Model reference has invalid generated-section markers')
    start, end = before.index(START), before.index(END) + len(END)
    return before[:start] + section + before[end:]


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--context-dir', type=Path)
    p.add_argument('--output', '--reference', dest='reference', type=Path, help='Private report path; --reference is a compatibility alias')
    p.add_argument('--hardware', type=Path, help='Optional hardware JSON input; otherwise use private context')
    p.add_argument('--cache', type=Path, help='Private cache path')
    p.add_argument('--diff', action='store_true', help='Display private report diff in this terminal')
    p.add_argument('--offline', action='store_true', help='Use the existing dated cache; never relabel it as fresh')
    p.add_argument('--bits', type=int, choices=(6, 8, 16), default=8, help='Weight precision for local memory estimates; default: 8 bits, minimum: 6 bits')
    p.add_argument('--workers', type=int, choices=range(1, 9), default=4)
    p.add_argument('--timeout', type=float, default=30)
    p.add_argument('--detail-max-age', type=float, default=24, help='Hours to reuse detail metadata; 0 refetches all detail pages')
    p.add_argument('--rubric', type=Path, help='Optional public rubric Markdown file for --export-public')
    p.add_argument('--source-commit', help='Source commit SHA recorded in public export metadata.json')
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--apply', action='store_true', help='Save the private generated report')
    mode.add_argument('--check', action='store_true', help='Exit 1 when reference evidence differs, 0 when current')
    mode.add_argument('--export-public', type=Path, help='Export sanitized public JSON, Markdown and metadata to an external directory')
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if not math.isfinite(args.timeout) or args.timeout <= 0 or not math.isfinite(args.detail_max_age) or args.detail_max_age < 0:
            raise RefreshError('Timeout must be positive; detail max age must be nonnegative')
        progress = lambda message: print(message, file=sys.stderr, flush=True)
        if args.export_public is not None:
            if args.hardware is not None:
                raise RefreshError('Public export cannot use a hardware profile')
            if args.reference is not None or args.diff:
                raise RefreshError('--output and --diff cannot be combined with --export-public')
            if args.source_commit is not None and not COMMIT_SHA.fullmatch(args.source_commit):
                raise RefreshError('Source commit must be a lowercase hexadecimal Git SHA')
            export_dir = outside_git(args.export_public)
            if export_dir.exists() and not export_dir.is_dir():
                raise RefreshError('Public export destination must be a directory')
            if args.cache:
                args.cache = outside_git(args.cache)
            else:
                root = context_root(args.context_dir)
                args.cache = private_path(root, root / 'cache/artificial-analysis.json')
            if args.cache.resolve() == export_dir.resolve() or export_dir.resolve() in args.cache.resolve().parents:
                raise RefreshError('Cache path must be separate from the public export directory')
            rubric_text = args.rubric.read_text(encoding='utf-8') if args.rubric is not None else None
            if rubric_text is not None and not rubric_text.strip():
                raise RefreshError('Rubric file must be nonempty')
            snapshot = load_snapshot(args.cache) if args.offline else refresh(args.cache, args.timeout, args.workers, args.detail_max_age, progress=progress)
            metadata = export_public(snapshot, export_dir, rubric_text=rubric_text, source_commit=args.source_commit)
            print(f'Exported public model guidance ({metadata["catalog_date"]}, {metadata["content_digest"]}).')
            return 0
        if args.rubric is not None or args.source_commit is not None:
            raise RefreshError('--rubric and --source-commit require --export-public')
        root = context_root(args.context_dir)
        args.reference = outside_git(args.reference) if args.reference else private_path(root, root / 'generated/model-guidance.md')
        args.cache = outside_git(args.cache) if args.cache else private_path(root, root / 'cache/artificial-analysis.json')
        explicit_hardware = args.hardware is not None
        args.hardware = args.hardware or private_path(root, root / 'context/hardware.json')
        if args.reference.resolve() in {args.cache.resolve(), args.hardware.resolve()} or args.cache.resolve() == args.hardware.resolve():
            raise RefreshError('Reference, cache and hardware paths must be different')
        # Refuse worktree output paths before any fetch or cache changes.
        before = args.reference.read_text() if args.reference.exists() else '# Private model guidance\n\n'
        replace_section(before, '')
        hardware = args.hardware
        if explicit_hardware and not hardware.exists():
            raise RefreshError('Explicit hardware input does not exist')
        machines = load_hardware(hardware) if hardware.exists() else []
        if not hardware.exists():
            print('Hardware is unknown; use context setup to add a private profile.', file=sys.stderr)
        snapshot = load_snapshot(args.cache) if args.offline else refresh(args.cache, args.timeout, args.workers, args.detail_max_age, progress=progress)
        after = replace_section(before, render(snapshot, machines, args.bits))
        if before == after:
            print('Model evidence is current.')
            return 0
        if args.check:
            print('Model evidence differs; run without --check to review, then --apply.')
            return 1
        if args.diff:
            print(''.join(difflib.unified_diff(before.splitlines(True), after.splitlines(True), fromfile=str(args.reference), tofile=str(args.reference) + ' (refreshed)')), end='')
        if args.apply:
            if (args.reference.read_text() if args.reference.exists() else '# Private model guidance\n\n') != before:
                raise RefreshError('Reference changed during refresh; run again to review the current file')
            atomic_write(args.reference, after)
            print('Private model guidance saved.')
        else:
            print('Preview only; add --apply to save private guidance, or --diff to inspect it locally.')
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f'ERROR {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
