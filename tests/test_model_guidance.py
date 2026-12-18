"""Model evidence refresh uses synthetic pages and disposable paths, never live clients."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from workbench import model_guidance as mg


def raw(slug, creator='OpenAI', **extra):
    return {'id': 'aa-' + slug, 'slug': slug, 'name': slug,
            'creator': {'name': creator}, 'releaseDate': '2026-10-20',
            'isOpenWeights': False, 'parameters': None, 'intelligenceIndex': 50,
            **extra}


def catalog():
    return [raw('sol'), raw('claude', 'Anthropic'), raw('gemini', 'Google'),
            raw('local', 'Other', isOpenWeights=True, parameters=27)]


def snapshot(records=None, **extra):
    return {'schema': 1, 'source': mg.MODELS_URL, 'fetched_at': '2026-10-20T12:00:00+00:00',
            'complete': True, 'models': list(map(mg.normalize, records or catalog())), **extra}


def page(records, split=False):
    payload = '28:["$","component",null,' + json.dumps({'initialModels': records}) + ']\n'
    chunks = [payload[:30], payload[30:]] if split else [payload]
    return '<html>' + ''.join('<script>self.__next_f.push(' + json.dumps([1, c]) + ')</script>' for c in chunks) + '</html>'


class ModelGuidanceTests(unittest.TestCase):
    def test_public_page_parser_handles_split_frames_without_executing_scripts(self):
        records = catalog()
        html = '<script>throw new Error("do not run")</script>' + page(records, split=True)
        self.assertEqual(mg.page_records(html), records)

    def test_public_page_reuses_concrete_catalog_records_for_react_references(self):
        records = catalog()
        payload = 'f:' + json.dumps({'currentModel': records[0], 'models': records[1:],
                                     'initialModels': ['$f:currentModel', '$f:models:0']})
        html = '<script>self.__next_f.push(' + json.dumps([1, payload]) + ')</script>'
        self.assertEqual(mg.page_records(html), records)
        self.assertEqual(mg.normalize(raw('QwQ-32B-Preview'))['slug'], 'QwQ-32B-Preview')

    def test_missing_or_truncated_public_data_fails(self):
        for html in ['<html>Blocked</html>', page([]), page(catalog()).replace('initialModels', 'newFormat')]:
            with self.subTest(html=html[:60]), self.assertRaises(mg.RefreshError):
                mg.page_records(html)

    def test_bad_source_values_remain_unknown_and_dates_and_slugs_are_checked(self):
        for value in [None, True, -1, float('nan'), float('inf'), '42']:
            with self.subTest(value=value):
                model = mg.normalize(raw('test', intelligenceIndex=value, parameters=value))
                self.assertIsNone(model['intelligence'])
                self.assertIsNone(model['parameters_billion'])
        self.assertEqual(mg.normalize(raw('zero', intelligenceIndex=0))['intelligence'], 0)
        for data in [raw('../bad'), raw('bad', releaseDate='not a date')]:
            with self.assertRaises(mg.RefreshError):
                mg.normalize(data)

    def test_detail_cost_object_and_estimated_score_are_preserved(self):
        model = mg.normalize(raw('sol', intelligenceIndexCostPerTask={'cost': {'total': 0.32}},
                                 intelligenceIndexIsEstimated=True))
        self.assertEqual(model['cost_per_task'], 0.32)
        doc = mg.render(snapshot([raw('sol', intelligenceIndexIsEstimated=True)] + catalog()[1:]), [])
        self.assertIn('| 50.0* |', doc)

    def test_local_estimate_uses_total_parameters_and_separate_budgets(self):
        machines = [{'name': 'workstation-a', 'memory_gib': 80, 'reserve_gib': 10},
                    {'name': 'workstation-b', 'memory_gib': 30, 'reserve_gib': 4},
                    {'name': 'unknown', 'memory_gib': None, 'reserve_gib': 4}]
        small = mg.normalize(raw('small', isOpenWeights=True, parameters=27))
        moe = mg.normalize(raw('moe', isOpenWeights=True, parameters=120, inferenceParametersActiveBillions=3))
        huge = mg.normalize(raw('huge', isOpenWeights=True, parameters=600, inferenceParametersActiveBillions=3))
        unknown = mg.normalize(raw('unknown', isOpenWeights=True))
        self.assertEqual(mg.local_machines(small, machines, 6), ['workstation-a', 'workstation-b'])
        self.assertEqual(mg.local_machines(small, machines, 8), ['workstation-a'])
        for bits in (6, 8):
            self.assertEqual(mg.local_machines(moe, machines, bits), [])
            self.assertEqual(mg.local_machines(huge, machines, bits), [])
            self.assertEqual(mg.local_machines(unknown, machines, bits), [])
        self.assertAlmostEqual(mg.weight_gib(27, 6), 21.6882, places=3)
        self.assertAlmostEqual(mg.weight_gib(27, 8), 28.9176, places=3)
        self.assertEqual(mg.local_machines(moe, machines, 16), [])

    def test_generated_evidence_preserves_handwritten_reference(self):
        before = '# Model guidance\n\nKeep verified pairs.\n'
        first = mg.replace_section(before, 'first')
        self.assertIn('Keep verified pairs.', first)
        generated = mg.START + '\nold\n' + mg.END
        before = '# Guidance\n\n' + generated + '\nUser notes.\n'
        after = mg.replace_section(before, mg.START + '\nnew\n' + mg.END)
        self.assertEqual(after, '# Guidance\n\n' + mg.START + '\nnew\n' + mg.END + '\nUser notes.\n')
        for text in [mg.START, mg.END, mg.END + mg.START, generated + generated]:
            with self.assertRaises(mg.RefreshError):
                mg.replace_section(text, 'new')

    def test_render_keeps_missing_scores_unknown_groups_variants_and_escapes_names(self):
        records = catalog() + [raw('local-low', 'Other', isOpenWeights=True, parameters=27,
                                   intelligenceIndex=None, release={'slug': 'local'}),
                               raw('unknown-size', 'Other', isOpenWeights=True, name='Unknown | <script>')]
        doc = mg.render(snapshot(records), [{'name': 'workstation-a', 'memory_gib': 80, 'reserve_gib': 10}])
        self.assertIn('Catalog checked 2026-10-20', doc)
        self.assertIn('1 release(s) meet', doc)
        self.assertNotIn('(https://artificialanalysis.ai/models/local-low)', doc)
        self.assertIn('Unknown &#124; &lt;script&gt;', doc)
        self.assertIn('unknown total parameter counts', doc)
        self.assertIn('not verified launch identifiers', doc)
        with self.assertRaises(mg.RefreshError):
            mg.render(snapshot(complete=False), [])

    def test_hardware_rejects_invalid_capacity_and_duplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'hardware.json'
            for machines in [[{'name': 'x', 'memory_gib': 30, 'reserve_gib': 32}],
                             [{'name': 'x', 'memory_gib': True}],
                             [{'name': 'x', 'memory_gib': 30}, {'name': 'x', 'memory_gib': 64}]]:
                path.write_text(json.dumps({'schema': 1, 'machines': machines}))
                with self.assertRaises(mg.RefreshError):
                    mg.load_hardware(path)

    def test_refresh_fetches_catalog_details_then_reuses_detail_cache(self):
        calls = []
        records = catalog()
        summaries = [{**r, 'releaseDate': None, 'parameters': None} for r in records]

        def fetch(url, timeout):
            calls.append(url)
            if url == mg.LEADERBOARD_URL:
                return summaries
            if url == mg.MODELS_URL:
                return [records[0]]
            return [r for r in records if url.endswith('/' + r['slug'])]

        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / 'cache.json'
            first = mg.refresh(cache, fetch=fetch)
            self.assertEqual(len(calls), 5)
            self.assertTrue(first['complete'])
            self.assertEqual(len(mg.load_snapshot(cache)['models']), 4)
            calls.clear()
            second = mg.refresh(cache, fetch=fetch)
            self.assertEqual(calls, [mg.LEADERBOARD_URL, mg.MODELS_URL])
            for a, b in zip(first['models'], second['models']):
                self.assertEqual({k: v for k, v in a.items() if k != 'detail_checked_at'},
                                 {k: v for k, v in b.items() if k != 'detail_checked_at'})

    def test_failed_detail_refresh_cannot_be_applied_offline_and_retry_reuses_successes(self):
        records = catalog()

        def fetch(url, timeout):
            if url == mg.LEADERBOARD_URL:
                return records
            if url == mg.MODELS_URL:
                return [records[0]]
            if url.endswith('/claude'):
                raise mg.RefreshError('HTTP 429')
            return [r for r in records if url.endswith('/' + r['slug'])]

        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / 'cache.json'
            with self.assertRaisesRegex(mg.RefreshError, '1 detail page'):
                mg.refresh(cache, fetch=fetch)
            saved = mg.load_snapshot(cache)
            self.assertFalse(saved['complete'])
            self.assertTrue(next(m for m in saved['models'] if m['slug'] == 'local')['detail_checked_at'])
            with self.assertRaises(mg.RefreshError):
                mg.render(saved, [])

    def test_embedded_catalog_avoids_redundant_detail_requests(self):
        calls = []
        records = catalog() + [raw(f'local-{i}', 'Other', isOpenWeights=True, parameters=8) for i in range(10)]
        def fetch(url, timeout):
            calls.append(url)
            if url == mg.MODELS_URL:
                return [records[0]]
            return records
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / 'cache.json'
            result = mg.refresh(cache, fetch=fetch, workers=1)
            self.assertTrue(result['complete'])
            self.assertEqual(len(calls), 3)
            self.assertEqual(len(result['models']), len(records))

    def test_fresh_catalog_score_overrides_cached_detail_score(self):
        records = catalog()
        old = snapshot()
        for m in old['models']:
            m['detail_checked_at'] = '2026-10-26T12:00:00+00:00'
        records[1]['intelligenceIndex'] = 55
        def fetch(url, timeout):
            return records if url == mg.LEADERBOARD_URL else [records[0]]
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / 'cache.json'
            cache.write_text(json.dumps(old))
            result = mg.refresh(cache, fetch=fetch, detail_max_age=1_000_000)
            self.assertEqual(next(m for m in result['models'] if m['slug'] == 'claude')['intelligence'], 55)

    def test_missing_provider_fails_before_cache_write(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / 'cache.json'
            with self.assertRaises(mg.RefreshError):
                mg.refresh(cache, fetch=lambda url, timeout: [catalog()[0]])
            self.assertFalse(cache.exists())

    def test_changed_detail_schema_fails_before_guidance_can_be_rendered(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / 'cache.json'
            def fetch(url, timeout):
                records = catalog()
                if url != mg.LEADERBOARD_URL:
                    for r in records:
                        r.pop('parameters')
                return records
            with self.assertRaisesRegex(mg.RefreshError, 'schema changed'):
                mg.refresh(cache, fetch=fetch)
            self.assertFalse(cache.exists())

    def test_cli_preview_apply_check_and_offline_provenance(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            reference, cache, hardware = [root / p for p in ('models.md', 'cache.json', 'hardware.json')]
            reference.write_text('# Reference\n\nKeep this guidance.\n')
            cache.write_text(json.dumps(snapshot()))
            hardware.write_text(json.dumps({'schema': 1, 'machines': []}))
            args = ['--reference', str(reference), '--cache', str(cache), '--hardware', str(hardware), '--offline']
            before = reference.read_bytes(), cache.read_bytes(), hardware.read_bytes()
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()), patch.object(mg, 'fetch_page', side_effect=AssertionError('offline network access')):
                self.assertEqual(mg.main(args), 0)
                self.assertEqual(before, (reference.read_bytes(), cache.read_bytes(), hardware.read_bytes()))
                self.assertEqual(mg.main(args + ['--check']), 1)
                self.assertEqual(mg.main(args + ['--apply']), 0)
                self.assertEqual(mg.main(args + ['--check']), 0)
            self.assertIn('Keep this guidance.', reference.read_text())
            self.assertIn('Catalog checked 2026-10-20', reference.read_text())
            self.assertIn('Estimates assume 8-bit weights', reference.read_text())
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                self.assertEqual(mg.main(args + ['--bits', '6', '--apply']), 0)
                self.assertEqual(mg.main(args + ['--bits', '6', '--check']), 0)
                self.assertEqual(mg.main(args + ['--check']), 1)
            self.assertIn('Estimates assume 6-bit weights', reference.read_text())

    def test_cli_rejects_path_aliases_and_bad_markers_before_fetch(self):
        with tempfile.TemporaryDirectory() as directory:
            reference = Path(directory) / 'models.md'
            reference.write_text(mg.START)
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()), patch.object(mg, 'refresh', side_effect=AssertionError('unexpected fetch')):
                self.assertEqual(mg.main(['--reference', str(reference)]), 2)
                self.assertEqual(mg.main(['--reference', str(reference), '--cache', str(reference)]), 2)

    def test_omniscience_and_hallucination_metrics_are_validated_and_rendered(self):
        good = mg.normalize(raw('sol', omniscience=-8.3, omniscienceAccuracy=0.605, omniscienceHallucinationRate=0.144))
        self.assertEqual(good['omniscience'], -8.3)
        self.assertEqual(good['omniscience_accuracy'], 0.605)
        self.assertEqual(good['hallucination_rate'], 0.144)
        for bad_omni in [-101, 101, True, float('nan'), '12']:
            self.assertIsNone(mg.normalize(raw('x', omniscience=bad_omni))['omniscience'])
        for bad_rate in [-0.1, 1.1, True, float('inf'), '0.5']:
            self.assertIsNone(mg.normalize(raw('x', omniscienceHallucinationRate=bad_rate))['hallucination_rate'])
            self.assertIsNone(mg.normalize(raw('x', omniscienceAccuracy=bad_rate))['omniscience_accuracy'])
        records = [
            raw('sol', omniscience=43.2, omniscienceHallucinationRate=0.582),
            raw('claude', 'Anthropic', omniscience=48.1, omniscienceHallucinationRate=0.503),
            raw('gemini', 'Google', omniscience=54.8, omniscienceHallucinationRate=0.144),
            raw('local', 'Other', isOpenWeights=True, parameters=27, omniscience=-8.3, omniscienceHallucinationRate=0.793),
        ]
        doc = mg.render(snapshot(records), [{'name': 'workstation-a', 'memory_gib': 80, 'reserve_gib': 10}])
        self.assertIn('| AA-Omniscience | Hallucination rate |', doc)
        self.assertIn('| 54.8 | 14.4% |', doc)
        self.assertIn('| -8.3 | 79.3% |', doc)
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / 'cache.json'
            legacy = snapshot()
            for m in legacy['models']:
                m.pop('omniscience', None)
                m.pop('omniscience_accuracy', None)
                m.pop('hallucination_rate', None)
            cache.write_text(json.dumps(legacy))
            loaded = mg.load_snapshot(cache)
            self.assertEqual(len(loaded['models']), 4)
            bad_cache = snapshot([raw('sol', omniscience=43.2)] + catalog()[1:])
            bad_cache['models'][0]['hallucination_rate'] = 1.5
            cache.write_text(json.dumps(bad_cache))
            with self.assertRaises(mg.RefreshError):
                mg.load_snapshot(cache)

    def test_leaderboard_records_without_top_level_slug_resolve_via_release_detail_pages(self):
        detail_records = [
            raw('astra-high', 'OpenAI', id='id-astra-high', release={'slug': 'astra'}, intelligenceIndex=61.1,
                omniscience=43.1, omniscienceHallucinationRate=0.53),
            raw('astra-max', 'OpenAI', id='id-astra-max', release={'slug': 'astra'}, intelligenceIndex=64.0,
                omniscience=43.2, omniscienceHallucinationRate=0.64),
            raw('claude', 'Anthropic', id='id-claude', release={'slug': 'claude'}, intelligenceIndex=51.8,
                omniscience=42.4, omniscienceHallucinationRate=0.639),
            raw('gemini', 'Google', id='id-gemini', release={'slug': 'gemini'}, intelligenceIndex=59.8,
                omniscience=53.8, omniscienceHallucinationRate=0.139),
            raw('local', 'Other', id='id-local', release={'slug': 'local'}, isOpenWeights=True, parameters=27,
                intelligenceIndex=33.7, omniscience=12.0, omniscienceHallucinationRate=0.4),
        ]
        # Leaderboard omits top-level slug and detail-only hallucination rate.
        leaderboard_raw = [{k: v for k, v in r.items() if k not in ('slug', 'releaseDate', 'omniscienceHallucinationRate')}
                           for r in detail_records]
        parsed = mg.page_records(page(leaderboard_raw))
        self.assertEqual(len(parsed), len(detail_records))
        calls = []

        def fetch(url, timeout):
            calls.append(url)
            if url == mg.LEADERBOARD_URL:
                return leaderboard_raw
            if url == mg.MODELS_URL:
                return [detail_records[2]]
            rel = url.rsplit('/', 1)[-1]
            return [r for r in detail_records if r['release']['slug'] == rel]

        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / 'cache.json'
            result = mg.refresh(cache, fetch=fetch, workers=1)
            self.assertTrue(result['complete'])
            # Two Astra variants share release 'astra', so only 3 release detail fetches (astra, gemini, local).
            self.assertEqual(len(calls), 5)
            by_slug = {m['slug']: m for m in result['models']}
            self.assertIn('astra-high', by_slug)
            self.assertIn('astra-max', by_slug)
            self.assertEqual(by_slug['astra-max']['hallucination_rate'], 0.64)
            self.assertEqual(by_slug['gemini']['hallucination_rate'], 0.139)

    def test_legacy_cache_missing_hallucination_rate_refreshes_detail_metadata(self):
        records = [raw('sol', omniscience=40.0, omniscienceHallucinationRate=0.55),
                   raw('claude', 'Anthropic', omniscience=42.0, omniscienceHallucinationRate=0.63),
                   raw('gemini', 'Google', omniscience=54.0, omniscienceHallucinationRate=0.14),
                   raw('local', 'Other', isOpenWeights=True, parameters=27, omniscience=10.0, omniscienceHallucinationRate=0.45)]
        old = snapshot()
        for m in old['models']:
            m['detail_checked_at'] = '2026-12-15T12:00:00+00:00'
            m.pop('hallucination_rate', None)
        calls = []

        def fetch(url, timeout):
            calls.append(url)
            if url == mg.LEADERBOARD_URL:
                return records
            if url == mg.MODELS_URL:
                return [records[0]]
            return [r for r in records if url.endswith('/' + r['slug'])]

        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / 'cache.json'
            cache.write_text(json.dumps(old))
            result = mg.refresh(cache, fetch=fetch, detail_max_age=1_000_000)
            self.assertGreater(len(calls), 2)
            self.assertEqual(next(m for m in result['models'] if m['slug'] == 'gemini')['hallucination_rate'], 0.14)

    def test_sanitize_snapshot_strips_local_fields_and_rejects_bad_or_incomplete_data(self):
        dirty = snapshot([
            raw('sol', omniscience=43.2, omniscienceHallucinationRate=0.2),
            raw('claude', 'Anthropic'),
            raw('gemini', 'Google'),
            raw('local', 'Other', isOpenWeights=True, parameters=27,
                inferenceParametersActiveBillions=4, licenseName='Apache-2.0',
                modelWeightsSourceUrl='https://example.com/weights'),
        ])
        dirty['hardware'] = {'machines': [{'name': 'private-box'}]}
        dirty['notes'] = 'personal preference'
        for m in dirty['models']:
            m['detail_checked_at'] = '2026-10-20T12:00:00+00:00'
            m['private_note'] = 'do not publish'
            m['account'] = 'example-account'
        clean = mg.sanitize_snapshot(dirty)
        self.assertEqual(set(clean), {'schema', 'source', 'fetched_at', 'complete', 'models'})
        self.assertEqual([m['slug'] for m in clean['models']], ['claude', 'gemini', 'local', 'sol'])
        for m in clean['models']:
            self.assertEqual(set(m), set(mg.PUBLIC_MODEL_FIELDS))
        text = json.dumps(clean)
        for forbidden in ('private-box', 'personal preference', 'detail_checked_at', 'private_note', 'example-account'):
            self.assertNotIn(forbidden, text)
        incomplete = {**dirty, 'complete': False}
        with self.assertRaises(mg.RefreshError):
            mg.sanitize_snapshot(incomplete)
        bad_active = snapshot()
        bad_active['models'][3]['active_parameters_billion'] = True
        with self.assertRaises(mg.RefreshError):
            mg.sanitize_snapshot(bad_active)
        bad_license = snapshot()
        bad_license['models'][3]['license'] = ['MIT']
        with self.assertRaises(mg.RefreshError):
            mg.sanitize_snapshot(bad_license)
        only_one = snapshot([raw('sol')])
        with self.assertRaises(mg.RefreshError):
            mg.sanitize_snapshot(only_one)
        for bad_snap in (
            snapshot(schema=True),
            snapshot(fetched_at='2026-10-20T12:00:00'),
            snapshot(source='https://example.com/models'),
        ):
            with self.assertRaises(mg.RefreshError):
                mg.sanitize_snapshot(bad_snap)
        bad_id = snapshot()
        bad_id['models'][0]['id'] = 123
        bad_weights = snapshot()
        bad_weights['models'][3]['weights_url'] = ['https://example.com']
        for bad_snap in (bad_id, bad_weights):
            with self.assertRaises(mg.RefreshError):
                mg.sanitize_snapshot(bad_snap)
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / 'cache.json'
            cache.write_text(json.dumps(snapshot(schema=True)))
            with self.assertRaises(mg.RefreshError):
                mg.load_snapshot(cache)

    def test_render_public_omits_private_hardware_and_escapes_fields(self):
        records = catalog() + [
            raw('moe', 'OpenCreator', isOpenWeights=True, parameters=120,
                inferenceParametersActiveBillions=12, licenseName='MIT | <tag>'),
            raw('unknown-size', 'Other', isOpenWeights=True, name='Mystery <model>'),
        ]
        doc = mg.render_public(snapshot(records))
        self.assertIn('## Public model evidence', doc)
        self.assertIn('### Hosted provider candidates', doc)
        self.assertIn('### Open-weight model candidates', doc)
        self.assertIn('MIT &#124; &lt;tag&gt;', doc)
        self.assertIn('Open-weight releases with unknown total parameter counts:', doc)
        self.assertIn('Mystery &lt;model&gt;', doc)
        self.assertNotIn('No machine profiles configured', doc)
        self.assertNotIn('This private report contains local recommendations', doc)
        zero_param = snapshot(catalog() + [raw('zero-p', 'Other', isOpenWeights=True, parameters=0)])
        zero_doc = mg.render_public(zero_param)
        self.assertNotIn('Open-weight releases with unknown total parameter counts:', zero_doc)

    def test_public_export_digest_ignores_volatile_timestamps_and_tracks_content(self):
        rubric = '# Rubric\n\nChoose carefully.\n'
        sha_a = 'a' * 40
        sha_b = 'b' * 40
        first_snap = snapshot(fetched_at='2026-10-20T06:17:00+00:00')
        first_snap['models'][0]['detail_checked_at'] = '2026-10-20T06:17:00+00:00'
        second_snap = snapshot(fetched_at='2026-10-21T06:17:00+00:00')
        second_snap['models'][0]['detail_checked_at'] = '2026-10-21T06:17:00+00:00'
        files_a, meta_a = mg.build_public_export(first_snap, rubric_text=rubric, source_commit=sha_a)
        files_b, meta_b = mg.build_public_export(second_snap, rubric_text=rubric, source_commit=sha_b)
        self.assertEqual(meta_a['content_digest'], meta_b['content_digest'])
        self.assertEqual(meta_a['files'], ['model-guidance.md', 'models.md', 'snapshot.json'])
        self.assertEqual(meta_a['source_commit'], sha_a)
        self.assertEqual(meta_b['catalog_date'], '2026-10-21')
        self.assertEqual(files_a['models.md'], rubric)
        self.assertIn('Catalog checked 2026-10-20.', files_a['model-guidance.md'])
        self.assertIn('Catalog checked 2026-10-21.', files_b['model-guidance.md'])

        changed_score = snapshot(fetched_at='2026-10-21T06:17:00+00:00')
        changed_score['models'][0]['intelligence'] = 62
        _, meta_score = mg.build_public_export(changed_score, rubric_text=rubric, source_commit=sha_b)
        self.assertNotEqual(meta_score['content_digest'], meta_b['content_digest'])

        _, meta_rubric = mg.build_public_export(second_snap, rubric_text='# Rubric\n\nUpdated.\n', source_commit=sha_b)
        self.assertNotEqual(meta_rubric['content_digest'], meta_b['content_digest'])

        files_no_rubric, meta_no_rubric = mg.build_public_export(second_snap, rubric_text=None, source_commit=sha_b)
        self.assertEqual(meta_no_rubric['files'], ['model-guidance.md', 'snapshot.json'])
        self.assertNotIn('models.md', files_no_rubric)
        self.assertNotEqual(meta_no_rubric['content_digest'], meta_b['content_digest'])

    def test_export_public_writes_metadata_last(self):
        written = []
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / 'export'
            with patch.object(mg, 'atomic_write', side_effect=lambda path, text: written.append(Path(path).name)):
                mg.export_public(snapshot(), out, rubric_text='# Rubric\n')
        self.assertEqual(written, ['model-guidance.md', 'models.md', 'snapshot.json', 'metadata.json'])

    def test_export_public_fails_closed_before_writing_files(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / 'export'
            with self.assertRaises(mg.RefreshError):
                mg.export_public(snapshot(complete=False), out, rubric_text='# Rubric\n')
            with self.assertRaises(mg.RefreshError):
                mg.export_public(snapshot(), out, rubric_text='   ')
            with self.assertRaises(mg.RefreshError):
                mg.export_public(snapshot(), out, rubric_text='# Rubric\n', source_commit='not-a-sha')
            self.assertFalse(out.exists())
            repo = Path(directory) / 'repo'
            subprocess.run(['git', 'init', str(repo)], check=True, capture_output=True)
            with self.assertRaises(ValueError):
                mg.export_public(snapshot(), repo / 'public', rubric_text='# Rubric\n')
            self.assertFalse((repo / 'public').exists())

    def test_cli_export_public_offline_and_flag_guards(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cache = root / 'cache.json'
            export_dir = root / 'export'
            rubric = root / 'models.md'
            hardware = root / 'hardware.json'
            cache.write_text(json.dumps(snapshot()))
            rubric.write_text('# Generic Rubric\n')
            hardware.write_text(json.dumps({'schema': 1, 'machines': []}))
            sha = '0123456789abcdef0123456789abcdef01234567'
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()), patch.object(mg, 'fetch_page', side_effect=AssertionError('offline network access')):
                rc = mg.main(['--cache', str(cache), '--export-public', str(export_dir),
                              '--rubric', str(rubric), '--source-commit', sha, '--offline'])
                self.assertEqual(rc, 0)
            self.assertEqual(sorted(p.name for p in export_dir.iterdir()),
                             ['metadata.json', 'model-guidance.md', 'models.md', 'snapshot.json'])
            meta = json.loads((export_dir / 'metadata.json').read_text())
            self.assertEqual(meta['source_commit'], sha)
            self.assertTrue(meta['content_digest'].startswith('sha256:'))
            self.assertEqual((export_dir / 'models.md').read_text(), '# Generic Rubric\n')

            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()), patch.object(mg, 'refresh', side_effect=AssertionError('unexpected fetch')):
                self.assertEqual(mg.main(['--cache', str(cache), '--export-public', str(export_dir), '--hardware', str(hardware)]), 2)
                self.assertEqual(mg.main(['--cache', str(cache), '--export-public', str(export_dir), '--output', str(root / 'out.md')]), 2)
                self.assertEqual(mg.main(['--cache', str(cache), '--export-public', str(export_dir), '--diff']), 2)
                self.assertEqual(mg.main(['--cache', str(cache), '--export-public', str(export_dir), '--source-commit', 'XYZ']), 2)
                self.assertEqual(mg.main(['--cache', str(export_dir / 'cache.json'), '--export-public', str(export_dir)]), 2)
                self.assertEqual(mg.main(['--rubric', str(rubric)]), 2)
                self.assertEqual(mg.main(['--source-commit', sha]), 2)

            # Incomplete cached snapshot preserves previously exported files.
            before_meta = (export_dir / 'metadata.json').read_bytes()
            cache.write_text(json.dumps(snapshot(complete=False)))
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                self.assertEqual(mg.main(['--cache', str(cache), '--export-public', str(export_dir), '--offline']), 2)
            self.assertEqual((export_dir / 'metadata.json').read_bytes(), before_meta)


if __name__ == '__main__':
    unittest.main()
