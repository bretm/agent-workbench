# Private model guidance

The model comparison tool combines public benchmark evidence with the user's private hardware profile. All private generated reports and local fetched caches stay outside repositories; only the sanitized, account-free public snapshot described below is published to `model-guidance-data`. The public model reference describes how to choose; it contains no user's inventory, access profile, or locally observed launch settings.

## Configure your situation

Run `python3 awb.py context setup` from the checkout. The guided conversation records available assistants, declared access, provider rotation and model preferences, and optional inference hardware. It asks one question at a time, supports unknown values, reviews the answers, and saves only after confirmation. Existing answers are retained; setup never reads credentials or changes authentication.

The default root is `~/.agents/agent-workbench/`. Use `--context-dir` or `AWB_CONTEXT_DIR` to choose another external directory. See the [private-context contract](../reference/private-context.md) for assistant-led updates and additional topics.

Hardware memory is usable GPU or shared inference memory in GiB, not necessarily total system RAM. Reserve space for the runtime and context cache. Unknown capacity produces no fit claims. Multiple machines are separate budgets; CPU offload and pooled memory are excluded.

## Refresh your report

```sh
python3 -m workbench.model_guidance
python3 -m workbench.model_guidance --apply
python3 -m workbench.model_guidance --offline --check
```

Defaults are `context/hardware.json`, `cache/artificial-analysis.json`, and `generated/model-guidance.md` beneath the private root. Missing hardware stays unknown. Preview may refresh the cache but does not replace the report. Use `--diff` to display the private report difference locally. `--apply` saves the report; `--check` exits 0 for current evidence, 1 for differences, and 2 for an error. These outputs do not need installer updates.

`--output` selects an alternative external report; `--reference` remains a compatibility alias. `--cache` selects an external cache and `--hardware` selects an input profile. Git worktree destinations are rejected before fetching or writing, including symlink aliases. Private context stays independent of the invoking directory and installed release.

Installed skills use `python3 -B <release>/runtime/awb-local.py models ...` with their recorded `--context-dir`. The bundled runtime works without the source checkout.

The fetcher uses Python 3.11+ and its standard library, with no API key or inference calls. It reads Artificial Analysis's public model and leaderboard pages—recording Intelligence Index, AA-Omniscience Index, Omniscience hallucination rate, pricing, and open-weight parameter counts; release detail pages use four workers and a 24-hour cache. Use `--workers 1` or `--detail-max-age 0` when needed. Offline runs preserve the original evidence date. Source-format changes fail explicitly; incomplete results cannot become an applied report.

Estimates use total model parameters and default to 8-bit weights plus 15% metadata allowance. `--bits 6` and `--bits 16` are supported. Runtime memory, quantization availability, licensing, context length, and actual performance still need verification. Benchmark rankings never change user preferences or client defaults automatically.

## Published public snapshot

A GitHub Actions workflow (`.github/workflows/publish-model-guidance.yml`) publishes a sanitized, account-free snapshot to the dedicated orphan branch `model-guidance-data` without churning `main` history. It runs daily (`17 6 * * *` UTC), on `push` to `main` touching `reference/models.md`, `workbench/model_guidance.py`, or the workflow file, and on `workflow_dispatch` (restricted to `refs/heads/main`).

The workflow runs `python3 -m workbench.model_guidance --export-public` with Python 3.11+ standard library only—no API keys, no inference calls, and no hardware or private context profile—writing cache, context, and export files strictly under `$RUNNER_TEMP`. Published files are served atomically from one Git commit via raw URLs that natively support `ETag` and `If-None-Match`:

- `snapshot.json`: sanitized public benchmark catalog (`schema`, `source`, `fetched_at`, `complete`, and allowlisted public model fields only; cache timestamps and any unexpected or local-only fields are stripped).
- `model-guidance.md`: rendered public Markdown guidance covering hosted provider candidates and open-weight candidates without any hardware profile table.
- `models.md`: the vendor-neutral selection rubric copied from `reference/models.md`.
- `metadata.json`: `schema`, `source`, `source_commit` (of `main`), `fetched_at`, `catalog_date`, `content_digest` (`sha256:...`), `model_count`, `in_scope_count`, and `files`.

Publication is change-only and fail-closed. `content_digest` hashes the sanitized catalog, rendered public guidance (with the `Catalog checked` date normalized), and rubric, excluding volatile timestamps and `source_commit`; if unchanged, no commit is pushed and the previous `ETag` is preserved. If Artificial Analysis is unreachable, rate-limited, blocked, or changes markup—or if any detail page or validation check fails—the workflow exits non-zero and leaves the previous published branch intact. It never attempts to bypass bot-protection challenges.

Privacy boundary: only public benchmark evidence and the generic rubric are published. Personal hardware profiles, provider accounts, subscriptions, and quota preferences remain strictly private and outside Git.

To generate the same public bundle locally into a directory outside Git:

```sh
python3 -m workbench.model_guidance \
  --cache /outside/repositories/aa-cache.json \
  --export-public /outside/repositories/public-export \
  --rubric reference/models.md
```

`--export-public` enforces the Git worktree guard, writes `metadata.json` last, and rejects `--hardware`, `--output`, and `--diff`. Re-exporting locally without `--rubric` leaves any pre-existing `models.md` in place; use a fresh directory when switching export options.

## Import older local data

`python3 awb.py context migrate --from /outside/repositories/legacy` previews imports of `model-hardware.json`, `artificial-analysis.json`, and optional `models.md` notes. Add `--apply` after review. Different existing destination content blocks migration; compare it and use a topic update instead. Import preserves original dates and unknowns and never deletes its source.
