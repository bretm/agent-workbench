---
name: triage-issues
description: Triage GitHub issues for readiness and autonomous vs. interactive execution using portable status and exec labels, clean issue bodies, and clear next steps.
---

Read [the work-record policy](../../reference/work-records.md), repository instructions (`AGENTS.md`), and the target issue(s), linked PRs, and existing repository labels before classifying or proposing edits.

## 1. Inspect current state before classifying

- Check open issues, linked pull requests, existing labels, and relevant repository docs or specs.
- When factory inspection tools (such as Vinge MCP `list_work_orders`) are available, check active work orders for the repository so an issue already running in the factory is classified `status:in-progress` rather than `status:ready`.
- Check whether repository docs (`AGENTS.md` or equivalent) state clear build and automated verification commands; flag missing repo-level verification docs as a gap rather than inventing commands inside individual issues.
- Respect repository privacy: keep product, library, and other non-infrastructure issues free of private infrastructure details, internal hostnames, factory URLs, or pool names.

## 2. Classify readiness (`status:*`) and execution mode (`exec:*`)

Assign **exactly one** `status:*` label to every triaged open issue, and at most one `exec:*` label (`exec:*` is required once triaged beyond unassessed `status:triage`). Use the canonical label names, colors, and descriptions defined in [the work-record policy](../../reference/work-records.md) rather than duplicating or inventing metadata here.

- **Readiness (`status:*`):**
  - `status:triage` — newly filed or unreviewed.
  - `status:needs-refinement` — understood, but still needs [grilling](../grilling/SKILL.md), [write-spec](../write-spec/SKILL.md), or [plan-sessions](../plan-sessions/SKILL.md) before work starts.
  - `status:blocked` — waiting on an unmet prerequisite, dependency, or external decision.
  - `status:ready` — outcome, scope boundaries, prerequisites, and verification are settled; ready to start.
  - `status:in-progress` — actively claimed (human or autonomous) or awaiting PR review/merge. Keep this coarse; linked PR state tracks review and merge (no `status:in-review` label).
  - **Deferred work:** Do not add a `status:deferred` label. Keep deferred items closed with a deferred disposition and reactivation conditions under [Issue closeout](../../reference/work-records.md).
- **Execution mode (`exec:*`):**
  - `exec:autonomous` — bounded, unambiguous, and verifiable with automated checks end-to-end (delivering a verified PR for human review and merge). Prefer this for deterministic engineering work (backend logic, APIs, CLI, data/parsers, refactors, deterministic UI plumbing, automated tests).
  - `exec:partial` — contains an automatable slice plus human-led work (such as visual/UX/3D taste, gameplay feel, open-ended decisions, or live infrastructure/secrets steps). Treat `exec:partial` as a triage/planning signal, never an automatic-pickup target; recommend splitting out the autonomous slice with [plan-sessions](../plan-sessions/SKILL.md) before autonomous pickup.
  - `exec:interactive` — human-led work (design/UX/3D taste, exploratory research, architectural grilling, live ops/secrets, or manual-only verification).

## 3. Apply the autonomous-ready bar

Only recommend **both** `status:ready` and `exec:autonomous` when every condition holds:

1. **Zero open forks:** Product and design decisions are settled (no unresolved `[NEEDS CLARIFICATION]` tags).
2. **Explicit boundaries:** Clear outcome and explicit scope exclusions.
3. **Clear starting point:** Prerequisites are met, with an explicit base branch/ref if not the default branch.
4. **Automated verification:** Deterministic automated checks (unit, integration, CLI, API, or automated browser tests) can verify the outcome without manual judgment or live secrets.
5. **Clean Markdown body:** Predictable fields (`Outcome`, `Scope exclusions`, `Prerequisites`, `Context`, `Automated verification`, `Human gate`) without stale stacked history or brittle machine-only metadata blocks.
6. **Author check when applicable:** If the repository's factory setup only accepts issues authored by the configured operator account, flag third-party or bot-authored issues before marking them ready for autonomous pickup.

If an issue is otherwise clear for a human but lacks deterministic automated verification or still has open judgment calls, keep it `exec:interactive`, `exec:partial`, or `status:needs-refinement` rather than stretching `exec:autonomous`.

## 4. Present a reviewable triage table before mutating

Unless the user explicitly authorized direct updates up front, present a concise triage summary and wait for approval before modifying GitHub labels or issue bodies:

- **Label inventory:** Note which of the 8 standard labels need to be created, and flag any overlapping legacy labels for the user's decision rather than deleting or renaming them silently.
- **Issue table:** For each issue, show current state, proposed `status:*` + `exec:*` labels, what is missing (if not `status:ready`), and the concrete next step (ready for autonomous dispatch, `grilling`, `write-spec`, `plan-sessions` split, unblock prerequisite, or interactive session).
- **Body tightening:** Note which issue bodies will be rewritten cleanly under [the work-record policy](../../reference/work-records.md) to supply missing `Outcome`, `Scope exclusions`, `Prerequisites`, `Context`, `Automated verification`, or `Human gate` fields.

## 5. Apply and read back

Once authorized:

1. Create any missing standard labels using the canonical names, hex colors, and descriptions in [the work-record policy](../../reference/work-records.md).
2. Update labels so every triaged open issue carries exactly one `status:*` and at most one `exec:*` label (with `exec:*` required once triaged beyond unassessed `status:triage`), keeping coordinating parents out of `status:ready` + `exec:autonomous`.
3. Close deferred items with a deferred disposition and reactivation conditions rather than leaving them open under a deferred label.
4. Rewrite authorized issue bodies cleanly without stacking historical status blocks or duplicating repo-wide procedures.
5. Read back the updated labels and issue bodies before reporting triage complete. Remember that GitHub labels convey intent and visibility—an autonomous factory owns preventing duplicate execution.

When relevant personal facts or preferences affect this task, use [private context](../../reference/private-context.md). Load only the needed topics; ask about consequential unknowns and save confirmed updates through its tool. Keep personalized profiles and reports private.
