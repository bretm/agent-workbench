---
name: plan-sessions
description: Split an agreed task into bounded autonomous-ready slices and interactive sessions, maximizing automated validation, minimizing human intervention, and supplying model/effort launch prompts for interactive work.
---

Read [the model reference](../../reference/models.md), [the work-record policy](../../reference/work-records.md), project instructions, the selected work record and relevant docs. Resolve repository facts yourself. Ask one question and wait when a missing decision materially changes the plan; explain what the choice changes for the user.

Confirm the agreed outcome, constraints, status owner and remaining uncertainty. Follow the work-record policy for ownership, labels, publication and completion, including express user overrides. Keep tentative exploration in conversation or an explicitly requested planning document; a request to plan does not authorize creating or publishing issues. Once adopted and publication is authorized, use GitHub issues for execution status, reusing existing owners and avoiding speculative issue trees or another status document.

Split the work into bounded slices with one coherent outcome and a reviewable exit condition each. Explain how the slices lead to the agreed result and where a research or decision step must settle uncertainty first. Keep scope credible for one bounded run or session. Distinguish intermediate completion from delivery and include any required PR and integration gates.

**Maximize automated validation and minimize human intervention:**

- Evaluate each slice by the nature of the work and assign its execution mode under [the work-record policy](../../reference/work-records.md):
  - **`exec:autonomous`** for deterministic engineering work (backend logic, APIs, CLI, data/parsers, refactors, deterministic UI plumbing, automated test suites) that can be verified with automated checks and delivered as a PR for human review and merge. Push as much validation as practical into automated checks.
  - **`exec:interactive`** only for work that genuinely needs human taste, judgment, or authority (visual/UX design, 3D look and feel, gameplay feel, open-ended research, architectural grilling, live ops/secrets, or manual-only verification).
- When starting from a mixed or `exec:partial` issue, actively separate the automatable foundation and automated tests into `exec:autonomous` child slices so human-led sessions stay small and focused on the taste or live gate. Keep a coordinating parent labeled `exec:partial` (never `status:ready` + `exec:autonomous` itself).
- Before recommending `status:ready` + `exec:autonomous` for a slice, confirm it meets the autonomous-ready bar in [the work-record policy](../../reference/work-records.md) (zero open forks, explicit scope exclusions, met prerequisites and base ref, deterministic automated verification, clean Markdown body).

For every slice, provide:

- Execution mode (`exec:autonomous` or `exec:interactive`), readiness (`status:ready`, `status:blocked`, or deferred activation conditions), prerequisites and dependencies, scope and explicit exclusions, and completion evidence (distinguishing automated verification from any human gate).
- **For `exec:autonomous` slices:** a clean Markdown issue body (`Outcome`, `Scope exclusions`, `Prerequisites`, `Context`, `Automated verification`, `Human gate`) ready for autonomous pickup or submission—do not attach a personal interactive launch prompt or interactive model/effort recipe.
- **For `exec:interactive` slices:** the session's role, a specific primary model and supported effort, the harness that supports them, and a short task-based rationale.

Provide one compact, fenced, copyable launch prompt for the next ready **interactive** session, with model, effort, rationale and setup guidance outside the fence. When the next ready slice is `status:ready` + `exec:autonomous`, identify it as ready for autonomous dispatch instead of writing an interactive launch prompt. If no slice is ready, state what must be resolved before launch instead of supplying an executable prompt.

Choose each interactive session's model and effort using the public model-selection guidance and relevant [private context](../../reference/private-context.md). Load the user's access, rotation preferences, role choices, and dated local launch evidence when available. Recommend from verified available options, explain the task-based reason, and respect explicit user choices. Ask for consequential missing access or preference facts rather than assuming a provider. Keep personalized inventories and generated comparisons private; include only the chosen model/client/effort and useful task rationale in shared plans.

Every interactive launch prompt must work without this conversation. Name the project, execution owner, accepted source state and bounded outcome. Link authoritative records for essential context, scope, exclusions, prerequisites and completion criteria. Reference shared project procedures for ordinary build, validation, preservation, publication and closeout; include task-specific exceptions, consequential constraints and checks. Require verifying the latest accepted prerequisite source and keeping `status:*` and `exec:*` labels reconciled under the work-record policy. Make local-only or uncommitted sources and unmerged work explicit so the next session can find the right starting point.

When a parent exists, keep the single next ready interactive prompt (or autonomous-dispatch readiness note) there; children and other continuation records link to it rather than duplicate it. Name the parent in interactive prompts and require reconciliation and read-back of the owner, labels, parent's child-status table, remaining gates, next step and affected dependents under the policy before finishing. With no parent, keep the prompt or readiness record in the execution owner or the requested conversational plan.

Maintain issue bodies as current plans: replace stale scope, prerequisites, labels and prompts instead of adding another status section. Parents coordinate (showing each child's status, execution mode when relevant, and remaining gates); ordinary children retain current status, outcome, remaining work, blockers, completion criteria and essential evidence links. Keep durable design and detailed evidence in appropriate existing repository docs. Check that every slice has the required information, ready autonomous slices meet the autonomous-ready bar, the next ready interactive session (if any) has a usable prompt, and blocked or deferred work has activation conditions without executable prompts. Apply the work-record policy's fresh-reader review before publishing. Finish by identifying the next ready autonomous slice or interactive session, or the condition that will make one ready.

Related skills: [triage-issues](../triage-issues/SKILL.md) for backlog triage and [write-spec](../write-spec/SKILL.md) for behavior invariants and verification plans.
