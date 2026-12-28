# Agent adapter contract

Shared content uses only portable `name` and `description` frontmatter, Markdown and relative references. No shared skill requires a particular question, issue, shell or skill-invocation tool. Tool names and invocation syntax belong in adapter documentation, not skills.

An adapter is a JSON file in `adapters/`, selected by `workbench.json`:

| Field | Meaning |
|---|---|
| `schema` | Currently 1 |
| `executable`, `verified_version` | Read-only `--version` probe and minimum verified version (same-major floor) |
| `home_directory`, `home_environment` | Default harness home relative to user home; supported environment override, or null when none is verified |
| `instruction_file` | Persistent global instruction file relative to harness home |
| `skill_scope`, `skill_directory` | `user` or `harness` root plus native relative skill path |
| `alternate_skill_directory` | Optional additional native location relative to harness home, checked for competing names |
| `additional_skill_directories` | Optional list of further native locations relative to harness home, checked for competing names |
| `shadow_files`, `project_shadow_files` | Files that may prevent default instruction loading |
| `project_skill_directories` | Native paths checked for duplicate personal skill names in a selected project root |
| `project_bridge` | Optional project compatibility file containing `@AGENTS.md`; null when native AGENTS loading suffices |
| `read_permissions` | Optional `settings_file` relative to harness home and `user_directories` relative to user home; grants recursive read access through JSON `permissions.allow` |
| `quiet_prompts` | Optional `settings_file` relative to harness home, `format`, and native preference `values`. TOML keys live under `[tui]`. JSON keys can address a root member or an immediate member of a named object. |
| `vinge_mcp` | Optional workstation MCP configuration file, location, format and transport used when the operator selects Vinge |
| `setup_url` | Official setup instructions for missing executable |

All adapter paths must be relative, contained paths. Core installation operates on files, links, managed sections and individually owned JSON permission rules. The current bridge primitive is a Markdown import; a future harness with a different mechanism may need a new primitive, without changing shared skills or transaction semantics. Do not pretend an unsupported import works. `--harness NAME` and `--harness-home NAME=PATH` accept manifest-selected future adapters without new hard-coded CLI switches.

The manifest's `harnesses` lists available adapters. On a fresh install, the core detects each adapter's `executable` on PATH and selects only installed clients. Optional `default_harnesses` restricts the detection candidates; when omitted, all available adapters are candidates. Explicit CLI/config selection and recorded installation targets take precedence. Detection does not imply version compatibility: the selected adapters' normal version probes still gate apply. No detected candidates is a clear error without writes.

Fresh reset inventory uses the same detection rule but only considers adapters declaring `workflow_reset`. Explicit and recorded selections are not silently filtered by capability or presence; unsupported reset targets and missing executables remain errors at their existing validation gates. A reviewed inventory records its client selection.

## Verified implementations

See the [Vinge workstation MCP validation](validation.md#vinge-workstation-mcp) for the native connection and discovery checks on these versions.

The installer supports Linux and macOS with the same adapter paths. The native client discovery probes below were run on Linux; macOS installer tests use stub client version probes and do not establish native client loading or instruction obedience. See [macOS evidence](validation.md#macos-support).

Codex 0.180.0: user skills are linked once through `~/.agents/skills`; no duplicate links are installed in `~/.codex/skills`. Bundled system skills remain enabled under `CODEX_HOME/skills/.system` (default `~/.codex/skills/.system`). Global agreements render into `CODEX_HOME/AGENTS.md` (default `~/.codex/AGENTS.md`). Overrides are flagged because they can shadow the chosen instruction file. Project `AGENTS.md` is native. Isolated app-server discovery and earlier plugin skill visibility probes passed; see [validation evidence and limits](validation.md#codex-01800-reverification). Sources: [skill discovery and symlinks](https://learn.chatgpt.com/docs/build-skills), [instruction precedence](https://learn.chatgpt.com/docs/agent-configuration/agents-md).

Claude Code 2.1.332: personal skills use its own `skills/` directory, default `~/.claude/skills`; `CLAUDE_CONFIG_DIR` changes that home. Global agreements render into its `CLAUDE.md`. The project `CLAUDE.md` import of `@AGENTS.md` remains compatible with native AGENTS loading and preserves existing local content. Bundled skills and commands remain enabled, and `skills/synced` is preserved as a client-managed directory through reset and health checks. Credential-free startup diagnostics discovered all installed skills through their links, with 31 bundled skills and one builtin plugin skill available. Inference and instruction obedience remain unverified. See [current evidence and limits](validation.md#deployment-client-compatibility). Sources: [skills and account sync](https://code.claude.com/docs/en/skills), [memory and imports](https://code.claude.com/docs/en/memory), [config location](https://code.claude.com/docs/en/settings).

Google Antigravity CLI 1.6.1: executable `agy`; agreements render into `~/.gemini/AGENTS.md`; project `AGENTS.md` is native. Global skills use symlinks in its standard `~/.gemini/config/skills` directory, pointing to the same managed content pack as other clients. A native `/skills` probe in a temporary home and disposable Git repository discovered all nine workbench skills through these links, and `/permissions` displayed the installer's global read grant. The earlier 1.5.7 probe established that `~/.agents/skills` was not a global discovery location. The adapter checks `~/.gemini/skills` and `~/.gemini/antigravity-cli/skills` for competing names. Project checks include `.agents`, `.agent`, `_agents` and `_agent` skill directories. No home environment override is assumed. `--harness-home antigravity=PATH` relocates installer destinations, not the CLI's runtime configuration. Workflow reset is unavailable until plugin visibility and configuration discovery have a verified contract.

Sources: [installation](https://antigravity.google/docs/cli/install/), [rules and native AGENTS loading](https://antigravity.google/docs/rules/), [skills](https://antigravity.google/docs/skills/), and [customization discovery](https://antigravity.google/docs/customization-discovery/). The documented personal directory is `~/.gemini/config/skills`; `~/.agents/skills` is not a global discovery location in the verified version. Listing skills establishes discovery, not instruction obedience. See [current evidence and limits](validation.md#antigravity-global-skill-location) and the [historical probe](validation.md#antigravity-cli).

The `read_permissions` contract adds `read_file(<user-home>/.agents)` to `antigravity-cli/settings.json` during ordinary install/update. This grants recursive reads of personal context and skills across projects. Only inserted rules become owned; pre-existing grants and unrelated settings stay user-owned. Explicit ask/deny rules and strict mode remain effective. The installer does not enable unrestricted non-workspace access or grant writes. Custom harness homes relocate the settings file; the grant still targets the selected user home's `.agents` directory. Sources: [CLI permissions](https://antigravity.google/docs/permissions?tab=cli) and [settings](https://antigravity.google/docs/settings?tab=cli).

Canonical references and license text accompany the installed content pack. Resolve references relative to the canonical target of the discovered skill path; all native skills point to that same pack. This relative layout is validated and Codex discovery was exercised. No agent-specific metadata or forced model/effort is embedded in shared skills.

## Shell permission baseline and linked worktrees

The workbench does not add broad command allowlists (`git`, `kubectl`, `ssh`, `scp`, or `gh`), weaken sandboxes, or auto-mount a main repository's `.git` directory. Instead, `agreements/working.md` instructs all three clients to emit single, unchained commands so each client's own permission rules can match reliably.

If you choose to opt in to narrower user-owned allow rules, keep the same boundary across clients:

| Category | Commands | Notes |
|---|---|---|
| Safe opt-in auto-allow (local/read-only) | `git status`, `git diff`, `git log`, `git show`, `git rev-parse`; `gh pr view`/`list`/`checks`, `gh run list`/`view`, `gh issue view` | Claude Code already treats many local read-only commands (including read-only `git`) as pre-approved inside the working directory, with exceptions such as `cd` + `git`, read-only `git` in another repo after `cd` (v2.1.325+), and unquoted globs on commands with write-/exec-capable flags (`find`, `sort`, `sed`, `git`). |
| Conditional opt-in | `kubectl describe`, `kubectl logs`, `kubectl get` | `kubectl describe` and `kubectl logs` are lower risk (though logs can still contain secrets if an application logs sensitive data); `kubectl get` is conditional because RBAC may expose secrets (for example, `kubectl get secret` or Secret fields embedded in other resources). |
| Keep on Ask (mutating/remote) | `ssh`, `scp`, `kubectl apply`/`patch`/`annotate`/`delete`/`exec`/`rollout`, `git push`/`reset`/`clean`/`rebase`, `gh pr merge`/`close`/`api`, `sudo`, `umount` | Leave these and other omitted commands (such as `git add`, `git commit`, and `gh pr create`) requiring explicit confirmation; do not add broad binary-level allow rules such as `command(git)` or `Bash(gh *)`. |

Prefix allow rules are not a standalone read-only security boundary: `git log`, `git diff`, and `git show` accept `--output=<file>`, `--ext-diff`, and `--textconv` (and `git diff --no-index` reads outside the repository), while `gh pr`/`issue`/`run` accept `-R`/`--repo` (other token-accessible repos), `--web`, `--watch`, and `gh run view --log`. Pair prefix rules with OS sandboxing and write restrictions, especially where a grant also covers unsandboxed execution.

### Verified opt-in syntax by client

These snippets reflect each client's documented format for the verified adapter versions. Apply them only to your own user-level or local-only configuration; the workbench installer does not manage shell allowlists.

- **Codex 0.180.0** (`~/.codex/rules/default.rules`, Starlark `prefix_rule()` — [rules docs](https://learn.chatgpt.com/docs/agent-configuration/rules)):
  ```python
  prefix_rule(
      pattern = ["git", ["status", "diff", "log", "show", "rev-parse"]],
      decision = "allow",
  )
  prefix_rule(
      pattern = ["gh", "pr", ["view", "list", "checks"]],
      decision = "allow",
  )
  prefix_rule(
      pattern = ["gh", "run", ["list", "view"]],
      decision = "allow",
  )
  prefix_rule(
      pattern = ["gh", "issue", "view"],
      decision = "allow",
  )
  ```
  Precedence is `forbidden` > `prompt` > `allow`. Codex splits linear chains of plain words joined by `&&`, `||`, `;`, or `|`, but does not split commands using features such as redirection (`>`, `>>`, `<`), substitutions (`$(...)`), env assignments (`FOO=bar`), globs (`*`, `?`), or control flow (`if`, `for`). Exact prefix order matters (for example, `git -C <dir> status` does not match). Check rules offline with `codex execpolicy check --rules ~/.codex/rules/default.rules -- git status`.

- **Claude Code 2.1.332** (`~/.claude/settings.json` for user-level rules, or repo-local `.claude/settings.local.json` which resolves through linked worktrees to the main checkout root — [permissions docs](https://code.claude.com/docs/en/permissions)):
  ```json
  {
    "permissions": {
      "allow": [
        "Bash(git status *)",
        "Bash(git diff *)",
        "Bash(git log *)",
        "Bash(git show *)",
        "Bash(git rev-parse *)",
        "Bash(gh pr view *)",
        "Bash(gh pr list *)",
        "Bash(gh pr checks *)",
        "Bash(gh run list *)",
        "Bash(gh run view *)",
        "Bash(gh issue view *)"
      ]
    }
  }
  ```
  Precedence is `deny` > `ask` > `allow`. Keep a space before the trailing `*` so `Bash(git status *)` matches `git status` and its arguments without matching unrelated prefixes. Every subcommand in a compound command must be allowed for it to run without a prompt.

- **Antigravity CLI 1.6.1** (`~/.gemini/antigravity-cli/settings.json` — [permissions docs](https://antigravity.google/docs/permissions?tab=cli)):
  ```json
  {
    "permissions": {
      "allow": [
        "command(git status)",
        "command(git diff)",
        "command(git log)",
        "command(git show)",
        "command(git rev-parse)",
        "command(gh pr view)",
        "command(gh pr list)",
        "command(gh pr checks)",
        "command(gh run list)",
        "command(gh run view)",
        "command(gh issue view)"
      ]
    }
  }
  ```
  Precedence is `Deny` > `Ask` > `Allow`. Literal `command(prefix)` rules match word-by-word on POSIX shells (or use `command(regex:<pattern>)`). `command(...)` covers matching commands both inside and outside the terminal sandbox. On POSIX, setting execution-hijacking environment variables (such as `PATH`, `HOME`, `LD_*`, `GIT_CONFIG*`, `GIT_SSH_COMMAND`, or `GIT_EXTERNAL_DIFF`) forces a full-line exact match; Windows shells (`PowerShell`, `pwsh`, `cmd`) require exact match by default (v1.5.8+). Antigravity's App docs additionally note that standard composition (`|`, `&&`, `||`, `;`, simple redirects) prefix-matches while `$(...)`, backticks, `<(...)`, and flags like `git -c core.pager=...` force an exact match.

### Linked-worktree sandbox caveat

A linked Git worktree stores its `.git` file as a pointer into the main repository's `.git/worktrees/<name>` directory. Under a terminal sandbox that mounts only the worktree root:

- Unlike file-tool-only rules in other clients (such as Claude Code `Read`/`Edit`), Antigravity's [terminal sandbox](https://antigravity.google/docs/sandbox) mounts `read_file(...)` paths **read-only** and `write_file(...)` paths **read-write**. A `read_file(...)` grant therefore cannot satisfy mutating `git` commands (`commit`, `switch`, `fetch`), which still need write access to the shared gitdir.
- Globally granting `write_file(...)` or mounting write access to a main repository's `.git` directory weakens isolation because Git config, hooks, and metadata are shared across every worktree.
- Practical options that preserve boundaries:
  1. Emit unchained `git` commands paired with narrow opt-in read-only rules above so inspection runs smoothly while mutating `git` commands still ask.
  2. Use the client's native worktree workflow when available so the client manages gitdir visibility itself.
  3. Use a client's automated permission-review mode where offered (Antigravity CLI defaults to `auto` on eligible individual accounts; Claude Code offers `auto` mode with a classifier; Codex relies on sandbox plus `prefix_rule` policies).

## Add another harness

Workflow reset is an optional adapter capability. `workflow_reset` declares bounded harness/user workflow paths, built-in directory exceptions, settings metadata, workflow-bearing keys and additional settings sources. A future adapter without this contract can install normally but cannot reset. Discovery emits review fingerprints; it never authorizes retirement. Core reset logic uses these declarations rather than agent-specific directory assumptions.

The workbench is additive to client-provided defaults. Declare bundled skill folders in `builtin_skill_directories` and other retained client-managed folders in the optional `preserved_skill_directories`. Each entry must be a single directory name. These folders are excluded from retirement and remain outside workbench ownership; clients can refresh them without failing health checks. Claude declares `synced` separately because account-synced content can include both vendor-provided and user-selected skills. Verify the client's bundled skills and commands remain available before updating its adapter version.

Reset state records the harnesses covered by that reset. Adding another harness ordinarily does not grant retirement authority over its configuration or extend reset health checks to it. Older reset state derives its coverage from the previously installed harnesses before an additive install expands that list.

The Codex contract also declares its plugin cache and verified TOML skill-control template. The core inventories cached plugin manifests, fingerprints skill paths and manages only the added control section. Missing manifests or unsupported formats block. Claude has no verified selective plugin control, so enabled plugins block its reset. Adapter version verification must cover both discovery and any declared visibility control.

1. Verify an installed version and primary docs: skill discovery, symlinks, metadata, persistent instructions, precedence, imports, effort control and runtime tool boundaries.
2. Add adapter data and a manifest entry. Use native global discovery if supported; do not duplicate personal workflow into projects unnecessarily.
3. Populate model capability/access evidence in the shared reference, keeping preference separate.
4. Exercise isolated bootstrap, adding the harness, conflicts, discovery and removal. Run representative prompts only when existing access permits; record behavioral limits separately.
5. Revalidate before raising `verified_version`. Same-major floor gating blocks older, unparseable and newer major CLIs while allowing newer minor/patch releases with a note so routine client updates do not block workbench installs.

Pi is not implemented. Autonomous orchestrators are outside this contract.
