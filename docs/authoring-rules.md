# Authoring durable working agreements and skills

Client installation checks verify discovery and file placement, not runtime instruction obedience. Real multi-turn sessions show a consistent gap: models reliably obey structured, checklist-shaped rules in always-loaded agreements, while drifting on abstract prose or rules buried inside on-demand skills—especially after context compaction.

Use these design rules when tightening `agreements/working.md`, shared skills, or reference docs.

| Principle | Why it matters | How to apply it |
|---|---|---|
| Pin compaction-critical rules in `agreements/working.md` | On-demand skills and reference files are evicted during context compaction; global agreements stay loaded | Put everyday non-negotiables (such as pasting ready prompts inline) directly in `agreements/working.md`, with fuller procedure in skills |
| Structure with `##` headings and Bad / Good contrasts | Dense prose walls blur together under long context; short contrastive examples hold up much better | Group agreements into scannable `##` sections and pair failure-prone rules with one-line synthetic Bad / Good examples |
| Prefer observable triggers over soft aspirations | Vague goals ("stay bounded", "be clear") rarely fire at the moment of drift | State concrete checkpoints (offer handoff after finishing a slice, pivoting tracks, or compacting; reproduce locally testable bugs before asking) |
| Keep shared rules portable across terminals and UIs | Not every client or terminal wrapper opens Markdown links or exposes the same tool syntax | Require full local paths to stay visible instead of hidden behind prose links; keep client-specific syntax in `adapters/` |
| Keep rule growth bounded | Adding paragraphs without pruning buries existing rules and adds permanent context overhead | Tighten or merge repetitive prose whenever adding a new check so total agreement length stays roughly flat |
| Distill audits into synthetic public patterns | Session logs expose real compliance gaps, but raw transcripts contain private paths, repos and operational details | Keep raw log analysis in ignored `.local/`; record only sanitized, synthetic examples (such as `example.com` or `/path/to/report.html`) in tracked files |

## Separating global agreements, skills, and project rules

Place each rule at the narrowest layer that keeps it reliable:

1. **Global agreements (`agreements/working.md`)** — Everyday cross-project habits that must survive long sessions and compaction without invoking a skill (reply clarity, local reproduction before asking, inline launch prompts, session boundaries, privacy, shell hygiene).
2. **Shared skills (`skills/*/SKILL.md`) and references (`reference/*.md`)** — Step-by-step workflows loaded on demand for specific operations (triaging issues, splitting multi-session plans, writing specs, full work-record closeouts).
3. **Project `AGENTS.md` and docs** — Repository-specific priorities, review boards, architecture boundaries and verification commands. Do not pull single-project rules into `agent-workbench` unless the failure mode recurs across unrelated projects.

## Auditing compliance without leaking private data

When a rule feels ignored in practice, check session transcripts before rewriting instructions:

- Separate **mechanical compliance** (command shape, closeout steps, policy reads) from **judgment drift** (missing context, unintroduced artifacts, bounced diagnostic questions, skipped handoffs).
- Check whether the violated rule actually lived in `agreements/working.md` or only inside an on-demand skill that was never read (or was evicted by compaction).
- Before committing any rule or documentation edit derived from a real audit, strip all repository names, issue titles, private domains, hostnames, workstation paths, model codenames and session IDs—replacing them with generic synthetic examples.
