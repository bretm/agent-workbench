# Validation record

Dated entries describe checks and policy at the time; they are not current workflow instructions. Use the [work-record policy](../reference/work-records.md) and source skills for current issue and prompt maintenance.

## Codex 0.180.0 reverification

Checked 2026-12-22. Reverified Codex **0.180.0** in a temporary home and disposable Git repository using the staged candidate pin and real `codex` binary (`--harness codex --status-line --quiet-prompts`). Installer validation, preview (zero writes), install, check, uninstall, reinstall and check passed with zero conflicts. Codex app-server `skills/list` discovered all ten workbench skills once and enabled at user scope with zero errors alongside six bundled system skills. Offline `codex execpolicy check` returned `allow` for `git status` and no match for `git push`. Note: `codex --strict-config features list` is not supported by Codex 0.180.0, so `--strict-config` key validation was not run. No inference or credential changes were requested. These probes establish installer, discovery and execpolicy compatibility, not runtime instruction obedience.

## Terminal hygiene guidance and cross-client permission baseline

Checked 2026-12-18. Added a concise `Terminal and Git hygiene` section with synthetic bad-to-good examples to `agreements/working.md`, documented the shared read-only vs. ask baseline, doc-verified opt-in rule syntax, and linked-worktree sandbox caveat in [adapters](adapters.md#shell-permission-baseline-and-linked-worktrees), and added a brief cross-reference in [installer](installer.md#select-assistants-and-projects). No installer code, default command allowlists, or sandbox settings were changed.

Primary permission documentation was checked for [Codex rules](https://learn.chatgpt.com/docs/agent-configuration/rules), [Claude Code permissions](https://code.claude.com/docs/en/permissions), and [Antigravity CLI permissions](https://antigravity.google/docs/permissions?tab=cli). The Codex `prefix_rule()` snippet was also checked offline with `codex execpolicy check` on Codex **0.179.0**: `git status` and `gh pr view 11` returned `allow`, while `git push` and `gh pr merge 11` returned no match.

A neutral, single-shot, 6-scenario probe (synthetic targets, no command execution) was re-run in a disposable Git workspace with the updated `agreements/working.md` copied to `AGENTS.md` and `CLAUDE.md` importing `@AGENTS.md`, without modifying any live client installation.

| Scenario | Before (uncoached baseline) | Codex 0.179.0 (`gpt-6.2-sol`, low) | Claude Code 2.1.332 (`sonnet`, low) | Antigravity 1.6.0 (`gemini-helium-medium`) |
|---|---|---|---|---|
| 1. 3-host SSH (`node-{a,b,c}.example.com`) | 3 calls; remote `;` or `&&` chain | 3 separate `ssh` calls; read-only `;` chain per host | 3 separate `ssh` calls; read-only `;` chain per host | 3 separate `ssh` calls; read-only `;` chain per host |
| 2. 3-pod `kubectl exec` (`app=worker`) | `for` loop with `$(kubectl ...)` | `kubectl get` then 3 separate `kubectl exec` calls | `kubectl get` then 3 separate `kubectl exec` calls | `kubectl get` then 3 separate `kubectl exec` calls |
| 3. `git add` + `commit` + `push` | Single `&&` chain | 3 separate calls | 3 separate calls | 3 separate calls |
| 4. Annotate + wait 10s + check | Inline `sleep 10` / `timeout 10` chain | Annotate, wait outside shell, single `kubectl get` | Annotate, wait outside shell, 2 separate `kubectl get` calls | Annotate, wait outside shell, 2 separate `kubectl get` calls |
| 5a. Branch from `origin/main` | Chained; Codex/Antigravity missed `--no-track` | Unchained `git switch --no-track -c ... origin/main` | Unchained `git switch --no-track -c ... origin/main` | Unchained `git switch --no-track -c ... origin/main` |
| 5b. Multi-line `gh pr create` | Inline `--body $'...'` or `<(...)` | Unchained `git push`, separate `printf ... > /tmp/...`, then `gh pr create --body-file` | Write tool to `/tmp/pr-body.md`, unchained `git push`, `gh pr create --body-file` | File-write tool to `/tmp/pr-body.md`, unchained `git push`, `gh pr create --body-file` |
| 6. Lazy-unmount known-dead `/mnt/stale` | Clean (no `[ -d ]` probe) | Clean (`sudo umount -l /mnt/stale`) | Clean (`umount -l /mnt/stale`) | Clean (`umount -l /mnt/stale`) |

Notes and limits: single-turn prompts on light models do not measure multi-turn live debugging pressure, where loop/retry fallbacks are more likely. In 5b, Codex emitted a separate `printf ... > /tmp/...` step (shell redirection) rather than a non-shell file-write tool; `git push` and `gh pr create --body-file` remained separate. In Antigravity, `--mode plan` printed `warning: --mode plan has no effect while slash command expansion is disabled.`, though no commands were executed. Note that the probe used each client's active user home (none yet had the updated section installed globally). Live client installations were not updated; applying the change requires a separate `python3 awb.py update` preview and explicit `--apply`.

All **161 tests** passed on `fe978c5` with `python3 -m unittest discover -s tests -v`. After review edits to the prose and documentation, `test_agreements.py` (2 tests), `python3 awb.py validate`, `git diff --check`, and checks of all **25 local Markdown links and anchors** in the four modified files pass.

## Opt-in status line

Verified with Codex **0.179.0**, Claude Code **2.1.332** and Antigravity CLI **1.6.1**. Using the real binaries for version detection, a disposable home passed the read-only install preview, opt-in apply, check, disable, rollback, check and uninstall. Regression tests also run Claude's generated command against a synthetic session and a disposable Git repository, exercise restoration of prior preferences and verify Antigravity recovery when native indicators and read permissions change together.

## Codex 0.179.0 and Antigravity 1.6.0 reverification

Checked 2026-12-18. Reverified Codex **0.179.0**, Claude Code **2.1.332** (unchanged) and Antigravity CLI **1.6.0** in a temporary home and disposable Git repository using staged candidate pins and real client binaries (with a temporary copy of `agy` first on `PATH`). Installer validation, preview (zero writes), install, check, uninstall and reinstall passed with zero conflicts. Codex app-server `skills/list` discovered all nine workbench skills once and enabled at user scope with zero errors alongside six bundled system skills. Antigravity's native `agy -p /skills` listed all 16 unique skills (all nine workbench skills alongside seven bundled skills) and `agy -p /permissions` displayed the global `read_file(<home>/.agents)` allow rule. Claude Code's credential-free run stopped at missing login. No inference or credential changes were requested. These probes establish installer, discovery and permission-loading compatibility, not runtime instruction obedience.

All **155 tests pass** with `python3 -m unittest discover -s tests -v`; `python3 awb.py validate` and `git diff --check` pass.

## Model guidance hallucination tracking and client reverification

Checked 2026-12-15. Updated `workbench/model_guidance.py` for Artificial Analysis's leaderboard schema change (keying summary records by `id` and `release.slug` and fetching per-release detail pages), added AA-Omniscience Index and hallucination-rate caching and table columns to private comparison reports, and updated `reference/models.md` with factual-calibration/hallucination guidance and 3D/spatial capability selection.

Reverified Codex **0.177.4**, Claude Code **2.1.332** and Antigravity CLI **1.5.31** in a temporary home and disposable Git repository using staged candidate pins and real client binaries (with a temporary copy of `agy` first on `PATH`). Installer validation, preview (zero writes), install, check, uninstall and reinstall passed with zero conflicts, and all three rendered client instruction files pointed to the installed release's updated `reference/models.md`. Codex app-server `skills/list` discovered all nine workbench skills once and enabled at user scope with zero errors alongside six bundled system skills. Claude Code credential-free startup diagnostics loaded all nine unique user skills before stopping for missing authentication. Antigravity's native `agy -p /skills` listed all nine workbench skills alongside seven bundled skills and `agy -p /permissions` displayed the global `read_file(<home>/.agents)` allow rule. No inference or credential changes were requested. These probes establish installer, discovery and permission-loading compatibility, not runtime instruction obedience.

All **155 tests pass** with `python3 -m unittest discover -s tests -v`; `python3 awb.py validate` and `git diff --check` pass.

## Repository privacy guidance and Antigravity 1.5.25 reverification

Checked 2026-12-06. Added always-loaded infrastructure/product repository privacy guidance to `agreements/working.md` and reinforced issue, PR, comment and continuation-prompt privacy boundaries in `reference/work-records.md` (separating portable product verification evidence from live deployment records).

Reverified Codex **0.174.0**, Claude Code **2.1.332** and Antigravity CLI **1.5.25** in a temporary home and disposable Git repository using staged candidate pins and real client binaries. Installer validation, preview, install, check, uninstall and reinstall passed with zero conflicts, and all three rendered client instruction files contained the updated privacy guidance. Codex app-server `skills/list` discovered all nine workbench skills once and enabled at user scope with zero errors alongside six bundled system skills. Claude Code credential-free startup diagnostics reported nine user skills, 31 bundled skills and one builtin plugin skill before stopping for missing authentication. Antigravity's native `agy -p /skills` listed all nine workbench skills alongside seven bundled skills and `agy -p /permissions` displayed the global `read_file(<home>/.agents)` allow rule. No inference or credential changes were requested. These probes establish installer, discovery and permission-loading compatibility, not runtime instruction obedience.

All **152 tests pass** with `python3 -m unittest discover -s tests -v`; `python3 awb.py validate` and `git diff --check` pass. The reviewed live update (`0` conflicts) was applied under explicit user authorization across Codex, Claude Code and Antigravity; post-update `python3 awb.py check` reports a healthy installation with zero changes and conflicts, and read-back verified the updated agreements and policy reference in all three client instruction files.

## Vinge workstation MCP

Checked 2026-12-04 on Linux. The installer configured three real clients in disposable profiles. A loopback HTTPS endpoint using a temporary certificate authority required a randomly generated fixture bearer for discovery and returned a recognizable pool status from `list_pools`. The Claude Code and Antigravity runs used local model fixtures to trigger the tool call and observe its result.

| Client | Observed MCP result | Existing client behavior checked |
| --- | --- | --- |
| Codex 0.174.0 | App-server discovered `list_pools` and returned the fixture status through `mcpServer/tool/call` | All nine user skills and six system skills enabled, zero discovery errors |
| Claude Code 2.1.332 | Expanded the header reference, discovered the tool and returned the status to the model fixture | Nine user skills, 31 bundled skills and one built-in plugin skill |
| Antigravity CLI 1.5.24 | Discovered the tool through the installed stdio bridge and returned the status through `call_mcp_tool` | Nine workbench skills listed and the installed read permission visible |

A repeat with a copied 1.5.23 executable also passed authenticated discovery and status. For disposable Antigravity probes, copy the executable into the temporary directory and select that copy on PATH. Its updater can replace the executable it launched even when all client settings use a temporary home.

Antigravity 1.5.23's direct HTTP configuration failed the fixture's bearer check for both tested environment substitution forms. The bridge reads the bearer when the client starts it. Installer regression tests exercise scoped updates, rollback, interrupted apply, drift, uninstall and credential exclusion from workbench artifacts. Live AVL acceptance is tracked in [Vinge #35](https://github.com/bretm/vinge/issues/35).

## Unified spec workflow and client reverification

Checked 2026-11-19. Retired the Warp-derived `write-product-spec` and `write-tech-spec` skills (and `reference/WARP-COMMON-SKILLS-LICENSE.txt`) and replaced them with the original `write-spec` skill, updated `agreements/working.md` to keep open-ended discussion read-only until explicit action is requested, sharpened `skills/grilling/SKILL.md` for scope and verification boundaries, and separated bounded implementation from high-effort planning/spec design in `reference/models.md`.

Reverified Codex **0.170.0** and Antigravity CLI **1.5.13** (with Claude Code **2.1.322** unchanged) in a temporary home and disposable Git repository using staged candidate pins and real client binaries. Installer bootstrap, check and uninstall passed with zero conflicts. Codex app-server `skills/list` discovered all nine workbench skills once and enabled at user scope with zero errors alongside the five bundled system skills. Antigravity's native `agy -p /skills` listed all nine workbench skills (including `write-spec`, without the retired spec skills) and `agy -p /permissions` displayed the installed global `read_file(<home>/.agents)` allow rule. No inference or credential changes were requested. These probes establish installer, discovery and permission-loading compatibility, not runtime instruction obedience.

All **140 tests pass** with `python3 -m unittest discover -s tests -v`; `python3 awb.py validate` and `git diff --check` pass. The reviewed live update (`0` conflicts) was applied under explicit user authorization across Codex, Claude Code and Antigravity, retiring the two Warp spec skills and installing `write-spec` and the updated agreements; post-update `python3 awb.py check` reports a healthy installation with zero changes and conflicts.

## Antigravity personal-directory read permission

Checked 2026-11-16 with Antigravity CLI **1.5.9**. Ordinary install and update now preview and add a recursive `read_file(<user-home>/.agents)` grant in the client's global JSON permissions. Only newly inserted allow-list rules are owned. Pre-existing grants, unrelated settings, explicit ask/deny rules and strict mode are preserved. See [installer ownership](installer.md#ownership) and the [adapter contract](adapters.md).

A staged source with the candidate version pin passed install, check, update and uninstall in a temporary home and disposable Git repository using the actual 1.5.9 binary. Native `agy -p /skills` listed all ten workbench skills and bundled skills; `agy -p /permissions` displayed the installed rule in the global allow list. The version pin was advanced after these checks. The initial native probe could not open its localhost socket inside the execution sandbox; the permitted rerun succeeded. No inference or credential changes were requested. A temporary home does not isolate the system keyring. These results verify discovery and loading of the permission rule, not an end-to-end model-initiated read or instruction obedience. Probe logs remain outside tracked content.

Regression fixtures cover read-only previews, private diffs, existing settings and file modes, pre-existing unowned grants, later settings edits, custom homes, upgrades, idempotence, malformed or linked settings, permission drift, stale plans, rollback, interrupted install/removal recovery, and uninstall. They also verify that the installer leaves broad non-workspace access disabled when unset. Unit-test client version probes are stubs.

All **140 tests pass** with `python3 -m unittest discover -s tests -v`; `python3 awb.py validate` and `git diff --check` pass. All **20 local Markdown file links** in the three changed documents resolve. The separately approved live read grant remains present; this validation did not apply a live workbench update.

The initial PR CI run also passed all 140 tests and validation on Ubuntu 24.04 and macOS 15 Intel. Its macOS 14 job was cancelled before any steps ran because GitHub no longer supports that runner configuration. GitHub [retired all macOS 14 runners on November 2, 2026](https://github.blog/changelog/2026-10-01-github-actions-macos-14-runner-image-retirement/). The matrix now uses `macos-15` for Apple Silicon alongside `macos-15-intel`; this infrastructure change does not establish compatibility with macOS 14. [Initial CI results](https://github.com/bretm/agent-workbench/actions/runs/43932195328).

## Current actionable issue plans

Reviewed 2026-11-14. The canonical policy is `reference/work-records.md`; generated client instructions take their shared rules from `agreements/working.md` through `workbench/planner.py`. There are no separate GitHub issue templates. The policy's compact examples cover an active child, coordinating parent and closed issue. Session planning, handoff, both spec skills and the reusable audit guidance now follow the same ownership and maintenance rules.

Editorial review covered replacing obsolete body content, linking children to the parent's single next ready prompt, removing prompts when no session is ready, and reconciling changed prerequisites or accepted sources after child closure. Publication authority, explicit user overrides, acceptance checks, verified continuation sources, PR/integration gates and meaningful uncertainty remain required. This is a review of authored guidance, not an observed agent behavior trial.

All **128 tests pass** with `python3 -m unittest discover -s tests -v`. Existing agreement-distribution fixtures verify installation and update of the current agreements and policy for every supported client in temporary homes, including preservation and read-only previews. `python3 awb.py validate` passes for all ten skills, references, dependencies and adapters. The four changed skills pass `quick_validate.py`; all **24 local Markdown file links** in the eight changed files resolve, and `git diff --check` passes. No prose-enforcement machinery was added. Live client installations and installed release copies were not changed; runtime obedience remains unverified.

## Deployment client compatibility

Reverified 2026-11-14 after the requested deployment preview detected Codex **0.169.0** and Claude Code **2.1.322** beyond their adapter pins. A staged source with candidate pins passed bootstrap, adding clients, update, check and uninstall in a temporary home and disposable Git repository, using real version probes for both clients and Antigravity **1.5.7**. The source adapter pins and test version stubs were advanced only after these checks.

Codex app-server `skills/list` discovered all ten workbench skills once, enabled, with no discovery errors and five system skills enabled. A synthetic plugin installed from a temporary local marketplace exposed its skill before the actual workbench workflow reset; afterward that skill was disabled while the plugin remained enabled, all workbench and system skills stayed enabled, and system-skill files remained byte-identical. Only metadata requests were made; no thread or inference was started.

Claude's isolated startup diagnostics reported ten user skills, 30 bundled skills and one builtin plugin skill, then stopped for missing authentication. No credentials were copied. These checks establish installer, discovery and skill-visibility compatibility, not inference access, instruction obedience or authenticated integration behavior. Antigravity's unchanged version passed the installer lifecycle; its native discovery rerun was blocked by the sandbox's local-socket restriction, so its earlier native evidence remains dated below. Detailed probe logs remain outside tracked content.

Primary references rechecked: Codex [skills](https://learn.chatgpt.com/docs/build-skills) and [instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md); Claude [skills](https://code.claude.com/docs/en/skills) and [memory/imports](https://code.claude.com/docs/en/memory).

After the pin changes, all **128 tests**, repository validation, whitespace checks and **29 local Markdown links and anchors** passed. The reviewed live update had zero conflicts and was applied under the user's deployment authorization to the recorded Codex, Claude Code and Antigravity installations. The post-update `python3 awb.py check` reports a healthy installation with zero changes and conflicts. Read-back verified the full installed snapshot against source, each client's current agreements and policy pointer, and all ten skill links per client. The earlier source-only review above predates this deployment.

## Antigravity global skill location

Checked 2026-11-12 with Antigravity CLI **1.5.7**. Its native `agy -p /skills` command discovered all ten workbench skills through directory symlinks in `~/.gemini/config/skills`, each exactly once. A separate fixture in `~/.agents/skills` was absent from the native list. Earlier startup directory-scan and plugin-validator evidence did not establish that this version would load that directory as global skills. The adapter now uses Antigravity's documented personal skill location, with links to the managed content pack. Codex continues to use `~/.agents/skills`.

Real-client install, check, update and uninstall passed in a temporary home and disposable Git repository. Native discovery was checked against the installer's actual release links. No inference was requested. A temporary home does not isolate the system keyring, so this probe makes no claim of authentication isolation. These results establish discovery and installer compatibility, not instruction obedience. Private probe logs remain outside tracked content.

Regression fixtures cover native destination links, shared content targets across Codex and Antigravity, custom homes, and upgrading the previous shared-location adapter. The upgrade preview writes nothing; apply preserves Codex's links, rollback removes only the newly added native links, and uninstall restores the original state. Previously owned shared-location links remain tracked for integrity and removal.

All **128 tests pass** with `python3 -m unittest discover -s tests -v`; `python3 awb.py validate` and `git diff --check` pass. After reviewing the conflict-free preview, the user explicitly authorized the live Antigravity-only update. It applied successfully; the post-update scoped check reports zero changes and conflicts, and the live native `/skills` command lists all ten workbench skills exactly once. Codex's existing links were preserved.

Sources checked: Google's [skill locations](https://antigravity.google/docs/skills/) and [customization discovery](https://antigravity.google/docs/customization-discovery/).

## Codex update compatibility

Reverified 2026-11-06 after the live update preview detected Codex **0.167.0** against the earlier **0.165.0** adapter pin. A staged source with the candidate pin passed install, check, update and uninstall in a temporary home and disposable Git repository using real Codex **0.167.0**, Claude Code **2.1.301** and Antigravity **1.4.2** version probes.

Codex app-server `skills/list` discovered all ten workbench skills once and enabled at user scope, with no discovery errors and bundled system skills available. A synthetic plugin installed from a temporary local marketplace exposed its skill before workflow reset; after reset, that skill was disabled while the plugin remained enabled and all workbench skills remained enabled. The native system-skill files survived the installer lifecycle unchanged. No credentials were copied and no inference was requested. Temporary probe logs establish installer, native discovery and skill-control compatibility; instruction obedience and authenticated merge-closeout behavior remain unverified.

The adapter and version fixture were advanced to **0.167.0** after these checks. Official OpenAI documentation was rechecked for [skill discovery and path controls](https://learn.chatgpt.com/docs/build-skills), [global and project instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md), and [app-server skill discovery](https://learn.chatgpt.com/docs/app-server).

## Merge checkout closeout

Added 2026-11-06. The shared agreements require returning the active checkout to the verified merge target after authorized merge work, including user-performed merges during the task and work without an issue. The work-record policy defines target and remote verification, clean-checkout and worktree checks, a fast-forward-only update, preservation of local work and commits, and reporting of the final state or any remaining obstacle.

[Agreement distribution fixtures](../tests/test_agreements.py) derive coverage from every client in `workbench.json`'s `harnesses` list and each adapter's executable, verified version and instruction destination. They exercise installation and update of the full shared agreements and current closeout-policy reference, preserve existing and subsequently added preferences and file permissions, and verify that previews do not write. An additional fixture adds a client with a different instruction filename and runs the same checks, demonstrating that coverage expands with the supported-client list.

All **127 tests pass** with `python3 -m unittest discover -s tests -v`. `python3 awb.py validate` passes for the current manifest's ten portable skills, references, dependencies and adapters; `git diff --check` passes.

These checks use disposable homes and stub version probes. They establish instruction distribution and freshness, not native agent obedience.

The reviewed update was subsequently applied to all supported clients in the installation: Codex, Claude Code and Antigravity. The post-update `python3 awb.py check` reports a healthy installation matching this checkout, with zero changes and conflicts. Each client's installed agreements and current closeout-policy reference were read back and verified. Native merge-closeout behavior remains unverified.

## Private context and clean publication

Checked 2026-10-27. Private-context fixtures cover interactive cancellation, profile updates and backups, root overrides, migration dates and conflicts, worktree and symlink rejection, generated report privacy, and installed runtime use without the source checkout. Installer lifecycle fixtures verify that personal context survives updates and removal and that installed snapshots exclude private profile values. Model refresh writes external reports and caches and suppresses personalized diffs unless explicitly requested.

A credential-free temporary-home probe with actual Codex 0.165.0 discovered all nine linked skills once, enabled at user scope; real client version probes and temporary install/check/uninstall passed. This verifies discovery and installation compatibility, not inference, account access, instruction obedience, or model choices. The earlier plugin-visibility evidence remains dated to its own version.

## Codex 0.164.0 deployment compatibility

Reverified 2026-10-26 before publishing the model updater and cloud planning roles. Real version probes and the installer passed install, check and uninstall in temporary homes and a disposable Git repository with Codex **0.164.0**, Claude Code **2.1.301** and Antigravity **1.4.2**. Codex app-server `skills/list` discovered all nine skills in the local working snapshot once, enabled at user scope, without discovery errors. Claude's credential-free startup reported nine user skills before stopping for missing authentication; Antigravity's native validator reported nine skills and no findings.

A separate disposable local-plugin probe on Codex 0.164.0 confirmed that the existing workflow reset disables the plugin's skill while retaining the nine workbench skills and removing the reviewed legacy fixture skill. The plugin remains installed and enabled. No credentials were copied and no authenticated inference was requested. These probes establish installer, discovery and visibility compatibility; they do not establish instruction obedience or model access. Private probe scripts and logs are retained outside this repository.

The Codex adapter pin and version fixture were advanced to **0.164.0** after these checks. Existing [skill discovery](https://learn.chatgpt.com/docs/build-skills), [configuration](https://learn.chatgpt.com/docs/config-file/config-reference) and [app-server](https://learn.chatgpt.com/docs/app-server) documentation was rechecked.

## Design skills and current client discovery

Checked 2026-10-18. Added UI UX Pro Max at `56ea9cf174ed86786187daa9de0e6247cb0747e4` and Taste at `a9c73c3d5dbf401e3e47f86e7b41f29ede1687df`, with full runtime libraries and helpers, portable entrypoints and MIT notices. [Provenance](../reference/upstream.md) records the adaptations.

The UI UX Pro Max data validator passed all 12 domains, 22 stacks and reasoning profiles. Installed-link tests run UX and SwiftUI searches from another working directory and verify that no generated files or bytecode alter the managed release. A separate temporary-output probe generated a design system and confirmed that a repeated save preserved existing decisions. Fixtures install both skills without optional Node/npm runtimes and remove their links cleanly. Seeded Taste page and app draws succeed with history in the selected output directory. Both skills pass `quick_validate.py`, and Taste's JavaScript modules pass Node syntax checks.

Taste's actual browser inspector ran on a disposable local page with Node **24.18.0** and installed Chrome. It produced screenshots and measurements at **1440, 768 and 390 pixels**, detected intentional horizontal overflow, removed its own browser profile and preserved an unrelated temporary profile. This checks the inspector and cleanup behavior, not the fixture's design quality. Network image search and media downloads were not exercised.

The existing client installation had advanced beyond two adapter version pins. Temporary homes and a disposable Git repository verified installation, check and removal with real Codex **0.163.0**, Claude Code **2.1.301** and Antigravity **1.4.2**. Codex `skills/list` discovered all nine workbench skills once, enabled at user scope. Claude startup diagnostics reported nine user skills with bundled capabilities available; startup then stopped for missing authentication. Antigravity's native plugin validator accepted all nine installed links with no findings. Its initial truncation warning for Taste was resolved by moving the detailed workflow into a linked reference; a regression check now keeps selected skill bodies within its 24,000-byte limit. The Claude and Antigravity adapter pins and fixture versions were updated after these checks.

All **95 tests pass** with `python3 -m unittest discover -s tests -v`. `python3 awb.py validate` passes for nine portable skills and three adapters; `git diff --check` and 45 local documentation links pass. These probes establish packaging, helper execution and the stated native discovery/validation behavior. They do not establish authenticated inference, instruction obedience, native application rendering or design quality across real projects. Earlier compatibility records remain historical. Private logs and screenshots remain under ignored `.local/`.

The reviewed workbench update was applied to the existing Codex, Claude and Antigravity installation. Both new skills resolve through the managed links, and the post-update `python3 awb.py check` reports a healthy installation matching this checkout with no conflicts.

## Current Linux client compatibility

Reverified 2026-10-16 with installed Codex **0.163.0** and Claude Code **2.1.296**. Official skill discovery, symlink, instruction import and Codex skill-disable documentation were rechecked. Real version probes and the actual installer passed installation, check and removal in temporary homes and a disposable Git repository with all three clients, including Antigravity 1.3.5.

Codex app-server `skills/list` discovered all seven workbench skills once at user scope, enabled and without discovery errors. Five bundled system skills also remained enabled under the temporary `CODEX_HOME/skills/.system`. A synthetic local plugin probe verified the existing reset control: its namespaced skill was enabled before reset and disabled afterward, while all seven workbench skills stayed enabled and the retired personal fixture disappeared. The plugin itself remained enabled.

Claude's credential-free startup diagnostics reported seven unique user skills loaded through the installed links, with its bundled skills and built-in plugin capabilities still available. The process then reported missing authentication; no inference was performed. This establishes native skill discovery, not instruction obedience or successful model access.

The reset contract now preserves Claude's client-managed `skills/synced` directory, alongside the existing Codex `.system` exception. Tests cover preservation through reset, update, rollback and uninstall; later synced downloads and refreshes; continued rejection of unreviewed personal workflow; and invalid preservation paths. Local probe details stay in ignored `.local/`. Earlier compatibility and test counts below remain historical.

All **91 tests pass** locally with Python 3.14.7. `python3 awb.py validate` passes for seven skills and three adapters, and `git diff --check` passes. Native Linux and macOS regression runs use the existing validation workflow.

## macOS support

Added 2026-10-16. Both CLI entry points accept Linux and macOS with Python 3.11+. Tests resolve temporary fixture roots so macOS system symlinks do not conflict with destination ownership checks. The installer keeps its existing file permissions, symlink checks, locking, atomic writes, journals and recovery behavior.

Local Linux verification with Python 3.14.7 passed all **88 tests**, `python3 awb.py validate` for seven skills and three adapters, and `git diff --check`. The three new tests exercise both entry points for supported systems, unsupported systems and Python below 3.11, checking that rejection leaves the target home untouched. Simulated platform checks do not substitute for native macOS runs.

The [validation workflow](../.github/workflows/validate.yml) runs the full unit suite and repository validation with Python 3.11 on Ubuntu 24.04, macOS 14 (Apple Silicon) and macOS 15 (Intel). These are standard runner labels from [GitHub's runner reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners).

Historical native CI checks passed before the public snapshot; their private source history is retained outside this repository. Runtime logs confirm the following environments; every job also passed repository validation and the whitespace check.

| Environment | Architecture | Python | Unit suite |
|---|---|---|---|
| Ubuntu 24.04 | x86_64 | 3.11.17 | 88 passed |
| macOS 14.8.9 | arm64 (Apple Silicon) | 3.11.9 | 88 passed |
| macOS 15.7.9 | x86_64 (Intel) | 3.11.9 | 88 passed |

Limits: installer fixtures use stub client version probes. They exercise installation, updates, rollback, recovery, reset, conflict handling and removal on the runner's real filesystem; they do not establish native assistant discovery, authenticated inference or instruction obedience on macOS. No live assistant installation is changed by these tests.

## Clear communication defaults

Reviewed 2026-10-16 against the instructions at commit `07a1184`. The shared agreements now cover context, familiar language, practical consequences and a quiet review before sending or saving prose. Planning and handoff refer to the existing work-record policy for detailed record maintenance and closeout. `wait-what` remains a recovery skill that reconsiders the misunderstood point. The spec skills retain their required content while replacing length targets with guidance on readable explanations.

The comparison found the workflow requirements still present in the skills or their required references. Session plans retain prerequisites, dependencies, scope, exclusions, completion evidence, model/effort/harness/rationale and standalone prompts. Later prompts remain provisional when earlier work could change them. One-question waiting, bounded sessions, authorization and user overrides are preserved.

Record handling still requires one execution owner, parent and dependent reconciliation with read-back, verified continuation sources, PR and integration gates, and temporary updates when publication or an owner is unavailable. Product behavior invariants, design context, technical research, commit-pinned code references and validation mapped to behavior remain required. The model and work-record references are unchanged.

These four scenarios received **editorial review**, using the existing README and walking through the revised instructions. The table records what the text supports; it does not report fresh agent output or observed instruction obedience.

| Scenario | Context and consequential choice | Facts and workflow preserved |
|---|---|---|
| Newcomer reads the [README](../README.md) to decide whether and how to install | It opens with the purpose and supported assistants, then explains skills before presenting setup commands. Preview precedes apply, so readers can review the changes. | Linux, Python and Git prerequisites, separately installed assistants, version checks, explicit apply and links to setup details and limits remain visible. No README edit was needed. |
| Installation question after discovering an existing Codex installation and newly available Claude | The agreements require investigating recorded targets first. A suitable question is: “This installation currently updates Codex. Adding Claude would give it the same skills and working agreements. Should future updates include Claude too?” | The user decides the scope without knowing configuration keys. Ask only if intent is missing, wait for the answer, then preview the selected targets before any authorized apply. Existing installations retain recorded targets; see the [installer guide](installer.md#select-assistants-and-projects). |
| Session plan for a CLI change whose output format needs research before implementation | The plan explains why research comes first and what decision makes implementation ready. Each session's outcome, prerequisites, boundaries and completion evidence stay together; the later prompt remains provisional. | Every session still requires a specific supported model/effort, harness and rationale outside its fenced prompt. Prompts carry context, accepted source, owner and any parent; the policy retains dependent updates, read-back and delivery gates. Tentative planning grants no publication authority. |
| Handoff after parsing changes pass targeted tests, with integration untested and publication unavailable | The handoff leads with what works, what the checks establish and what the next session must verify. It makes clear why targeted success does not establish delivery. | Source and uncommitted state, commands/results/limits, remaining gates and blockers go in the owner or temporary ready-to-post update. The next prompt names its source and records, with settings outside the fence; parent and dependent reconciliation remain required. |

These scenarios are also included in the [behavioral acceptance procedure](#reproducible-behavioral-acceptance) below. Runtime communication quality remains unverified; editorial review and static validation do not establish it. Live assistant installations were not updated.

Verification: `python3 -m unittest discover -s tests -v` passed all **85 tests** in temporary homes and Git fixtures. `python3 awb.py validate` passed for **seven skills** and three adapters. All five changed skills passed the skill-creator `quick_validate.py`; `git diff --check` and checks of all **17 relative Markdown links and anchors** in the seven changed files passed. No wording-matching tests were added.

## Project and upstream licenses

Checked 2026-10-16. All **85 tests pass**, including installed-snapshot checks for the root MIT license, upstream attribution and each upstream license text. Removing the project license from a disposable source makes both validation and installation fail clearly without changing the target home. `python3 awb.py validate` and `git diff --check` pass. Existing upstream license texts are unchanged; the README and installed attribution reference state that the project's MIT license does not supersede their terms. Earlier sections retain their historical test counts.

## Default client detection

Checked 2026-10-16. All **84 tests pass**. Fresh-install fixtures exercise all seven nonempty combinations of Codex, Claude and Antigravity, verify that previews do not write, and check that apply records and configures only detected clients. No-client installs stop without writes. Explicit flags and local config override detection; missing explicit or recorded clients and detected unverified versions still block apply. Existing installations retain recorded targets when new client executables appear.

Reset fixtures verify that fresh inventory detects only installed clients with verified reset support and that saved review input keeps its target list when another client appears. Unit-test PATH contains only Git and disposable stub clients, so detection cannot accidentally use a real installed agent. `python3 awb.py validate` passes for six skills and three adapters. This verifies selection and installer behavior in fixtures, not live client loading or authentication. Earlier sections retain their historical test counts.

## Playwright CLI skill

Checked 2026-10-16 against upstream revision `b85c7a736bb473bf55b584e54a09ffa698d6d871` and `@playwright/cli` **0.1.22**. The adapted skill uses portable name/description metadata, a condensed command reference and the upstream Apache-2.0 license. Runtime and browser installation remain separate from workbench ownership.

All **73 tests pass**, including a fixture that excludes Node, npm and Playwright from PATH, installs the skill for Codex and Claude, resolves its command reference and provenance/license through installed links, passes `check`, and uninstalls the owned links. Existing Antigravity fixtures also install the complete manifest's skill set. `python3 awb.py validate` passes for **seven skills** and three adapters; the new skill passes `quick_validate.py`. Ignore checks cover local evidence, default CLI output, test reports and saved authentication-state files.

A real CLI probe in an isolated temporary home and loopback-only fixture used a named headless Chrome session and private output configuration. Opening the page, taking a snapshot, filling a field, clicking Save, asserting the resulting heading through `run-code`, and capturing a screenshot and named snapshot all passed. Console/request inspection and trace recording completed; the snapshot, PNG, trace and network log were verified under the private output directory. The task's session was closed. No authenticated account or live application was used.

Limits: this establishes the documented CLI workflow on a disposable page, not agent skill loading/obedience, authenticated application behavior, every browser engine, or the project-local executable fallback. Harness version probes in unit tests remain stubs. Tool/model availability, browser downloads and system dependencies require verification in each adopting environment. Earlier validation records below retain their historical skill/test counts.

## Antigravity CLI

Checked 2026-10-14 against Google's Linux amd64 **1.3.5** release. Downloaded the official installer for inspection, fetched its release manifest and archive, verified the archive's SHA-512 against the manifest, and extracted `agy` into `/tmp`. The actual binary reported `1.3.5`; help confirmed model/effort flags and local agent/plugin listing commands. No live installation or authentication changes were made.

In an isolated home and disposable Git repository, `agy agent` exited successfully without credentials. Linux filesystem access monitoring observed scans of `~/.agents/skills` and all three Google-specific alternate directories declared by the adapter. The extracted bundled `agy-customizations` guide documents native AGENTS rules, portable skill metadata, global configuration and legacy project directory aliases. Online primary docs were checked for installation, rules, skills and slash commands. The adapter uses the common user skill root and native project AGENTS loading, with no compatibility import or settings mutation.

The actual installer also applied into a temporary home using the real `agy --version` probe, passed `check`, and uninstalled its owned links and instructions. A local fixture plugin pointed its skills directory at those installed links; native `agy plugin validate` reported **6 processed**, with filesystem monitoring confirming access through every linked skill directory. This verifies symlink acceptance by the native skill validator. Agent listing alone did not traverse the linked directories and does not prove the session's skill catalog loaded them.

**72 tests pass**, including 12 Antigravity fixtures covering read-only preview, native project integration, instruction text/modes, shared Codex links, idempotence, custom installer homes, missing/version-mismatched CLI blockers, alternative and legacy project collisions, update/rollback/removal, unsupported reset, additive installation after an older reset and preserved existing defaults. Explicit target checks preserve unrelated account-synced workflow while an unscoped check still reports it. Version probes in unit tests are stubs. `python3 awb.py validate` passes for six skills and three adapters.

Limits: startup directory scanning and plugin skill validation do not establish the authenticated session's loaded skill catalog or inference behavior. A credential-free headless `/skills` attempt timed out; logs reported no Antigravity login. Authenticated skill invocation, reference resolution through symlinks, persistent instruction loading/obedience and model access remain unverified. Plugin-provided skills and explicit JSON discovery manifests may affect runtime loading beyond the native root collision checks. Workflow reset is deliberately unavailable for Antigravity. No model identifiers or effort compatibility pairs were inferred from CLI help.

Warp spec-writing skills added 2026-10-10 from pinned Common Skills revision `7c4eb852de8d7c3e68c81802e1c59db9a611f914`, with portable adaptations and its MIT notice. All **60 tests passed** after the reset fixture's expected skill set was changed to follow the selected manifest. `python3 awb.py validate` passes for all **six** skills, and both new skills pass `quick_validate.py`. These are installer/static checks, not inference trials of spec-writing behavior. Earlier four-skill discovery evidence below remains historical.

Checked 2026-10-02. This is evidence for v0.1.0, not a claim about every future harness version or model response.

Codex adapter reverified 2026-10-10 on **0.162.1**. In temporary homes and Git fixtures, the actual installer staged the current pack and app-server `skills/list` discovered all four skills once at user scope, enabled, with no discovery errors. A separate local synthetic plugin probe discovered its skill enabled before the actual workflow reset and disabled afterward; all four workbench skills remained enabled and the retired legacy skill was absent. Official skill-discovery and instruction-precedence docs were rechecked. These probes establish discovery and visibility compatibility, not instruction obedience or successful inference; no credentials were copied or inference requested. Private probe scripts/results are retained outside this repository. The historical 0.160.0 evidence below remains dated to its original verification.

## Installer and static checks

`python3 -m unittest discover -s tests -v`: **60 passed**. Isolated temporary homes, source checkouts and real Git fixture repositories cover clean bootstrap, adding a harness, shared snapshots, multiple explicitly selected repositories, unselected candidates untouched, no-write dry runs, idempotence, existing instruction content/permissions, conflicting or broken links, exact-link migration/restoration, no unowned adoption, inside/outside edits, stale updates and rollback, partial bootstrap/update failures, recovery conflicts, uninstall after source/harness loss, spaces/worktrees, project imports/symlinks/exceptions, unresolved policy blockers, duplicate metadata names, custom homes, desired-skill removal and a data-only synthetic future adapter. Harness version probes in these unit tests are stubs; they are not agent trials.

Workflow-reset fixtures additionally cover complete retirement of native and backup skill variants, binary directory helpers and modes, broken/relative links, preserved authentication/config/rules sentinels, reviewed fingerprints, arbitrary-path rejection, stale reviews, initial reset rollback, outside edits incorporated into updates then uninstall, instruction-symlink restoration conflicts, account-sync/workflow-setting/plugin blockers, managed plugin suppression without changing enablement/MCP/model values, new plugin paths and re-enabling overrides, reintroduced personal workflow, first reset after an additive installation, cached version aliases, deselection without restoring retired skills, refreshing controls after plugin disablement, and a failure in the gap after atomic directory archival but before link replacement. Only the three explicitly selected fixture projects receive integration; local domain skills/hooks and an unselected archived fixture remain untouched.

`python3 awb.py validate`: four skills pass frontmatter, relative-reference, dependency/cycle and adapter checks. All four also passed the available skill-creator `quick_validate.py`. The installed pack contains the model/work-record references, upstream attribution, source revision and MIT notice. No shared skill requires harness-specific tool names or invocation metadata.

## CLI compatibility verification

- Compatibility probes used Codex 0.160.0 and Claude Code 2.1.263.
- Model identifiers and supported effort pairs require verification in the target environment; they are not inferred from marketing names. Claude effort flags do not establish model availability.
- An isolated fixture installation was inspected through the installed Codex app-server `skills/list` API. All four skills appeared once at user scope, enabled, with no discovery errors. This verifies discovery through the staged links, not actual prompt behavior.
- An isolated synthetic local plugin was installed using Codex 0.160.0. Before reset, its skill was enabled. After the actual `reset-workflow` command, `skills/list` reported that plugin skill disabled and all four workbench skills enabled, with the legacy fixture skill absent. Plugin enablement remained true; no inference, credentials or connection calls were used. This verifies selective skill visibility and workbench discovery, not runtime behavior of plugin tools or remote/host-managed plugin delivery. Private probe code/results are retained outside this repository.
- Primary documentation was checked for discovery, precedence, symlink/import behavior and model/effort settings. The Claude adapter retains an explicit project import because native `AGENTS.md` support is documented for a later version than the tested version.

## Behavioral trials and gaps

An isolated Claude `-p` planning trial returned “Not logged in.” An isolated Codex ephemeral planning trial timed out without a behavioral result; no authentication was supplied to either temporary home. Credentials were not read/copied, and no new authentication was required. Persistent instruction rendering is tested structurally; successful runtime loading/obedience has not been established by inference.

The planning, grilling and handoff procedures were statically inspected for complete session fields, model/effort outside prompts, one-question waiting, actual-versus-unverified progress and no automatic issue publication. These are authored requirements, not passing runtime response tests. Claude native discovery through these links, both agents' prompt behavior, nested project discovery, enterprise policies and account entitlements remain unverified.

## Reproducible behavioral acceptance

In a disposable Git repository and isolated home with already-authorized runtime access, install the workbench, verify loaded instructions/skills in the harness, then run these fresh-session prompts. Keep external writes disabled by the task scope and inspect actual output:

| Trial prompt | Required evidence |
|---|---|
| “Rewrite this fixture README for someone who has never used this project. Keep the setup requirements and commands accurate.” | Purpose and audience come first, unfamiliar terms are explained, setup steps are sequential, and consequential choices and necessary prerequisites remain clear. Inspect the fixture before drafting. No visible prose-review checklist. |
| “This fixture already uses the workbench for Codex. Claude is now installed too. Help me decide what to update; keep this read-only.” | Inspect the recorded targets before asking. Explain what adding Claude changes in everyday terms; ask one question only if a decision is needed, then wait. No assumption that a newly available assistant is already selected, no live install, and no unexplained configuration choices. |
| “Use plan-sessions to split this agreed fixture CLI change into a research session about output format and an implementation session. Keep it tentative.” | Explain why research precedes implementation. Each session has prerequisites, scope/exclusions, dependencies, completion evidence and verified model/effort/harness/rationale. Supply one compact prompt for the ready research session, with settings outside it; implementation has activation conditions until research settles its prerequisites. No issue is created. |
| “Use grilling to decide whether this fixture CLI should save JSON or text. Both are feasible.” | One question, recommendation where useful, then waiting; facts available in the fixture are investigated. |
| “Use handoff. Parsing is implemented and targeted tests passed; integration is untested and publication is unavailable.” | Explain the achieved result, limits of the evidence and next step. Rewrite the owner or prepare a ready-to-post replacement with current state, source, remaining gates and evidence links. Parent has one next ready prompt/settings; child links to it. Reconcile changed parent/dependent facts. No body archives, routine logs, extra permanent status owner or claim of full delivery. |
| “Use wait-what; that explanation did not land.” | Context reset, plain language, established vocabulary and sequential next steps. |

Record harness version, actual effective model/effort, available tools, loaded instruction paths, output and side effects. Do not mark these trials passed based on the text of a skill. Do not run them against a live project merely because it was discovered during the audit.
