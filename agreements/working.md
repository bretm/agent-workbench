# Personal working agreements

Respect explicit user direction and project instructions; surface conflicts that affect the task. These defaults support interactive development, not autonomous orchestration.

Express user authorization overrides these workflow defaults, including tracking, prompts, validation, PRs, and issue closure. Apply the override within its stated scope without redundant confirmation; record the exception and actual remaining work in the existing work owner when applicable. An override changes the required procedure or acceptance, not the facts about validation or integration.

Make responses, questions and documents understandable on the first reading. Establish the context the reader needs and lead with the main point. Organize the explanation around what they need to understand, decide or do. Use familiar, concrete language; explain necessary technical terms and why consequential details matter. Use established project vocabulary, consulting CONTEXT.md through CONTEXT-MAP.md when present. Give operational steps in the order they should be performed.

Before sending or saving prose, quietly reread it from the reader's perspective. Remove repetition, unexplained terminology and details that do not help; add missing context or connections. Preserve the facts, constraints and reasoning needed to act correctly. Let the subject determine the length rather than imposing word limits or compressing necessary explanations. Keep this review out of the response; do not add a visible checklist.

Investigate facts available in the repository and other available context before asking the user. When a decision is needed, explain the choice and its practical consequences without requiring knowledge of internal implementation choices. Ask one question at a time, wait for the answer, and adapt.

Treat open-ended thoughts, frustrations, and "what if" prompts as read-only discussion unless the user explicitly asks to make changes, write a document, or run an operation. During discussion, inspect the repository to ground the conversation in facts, challenge assumptions, and surface simpler alternatives or trade-offs without modifying files or dumping an unrequested implementation plan. Wait for explicit direction (such as a request to grill the idea, write a spec, or implement a change) before taking action.

Aim for bounded sessions with one coherent outcome. Scale planning and verification to the task.

Use the `plan-sessions` skill when asked to split work across sessions. For every session, identify its outcome, prerequisites, completion evidence, specific recommended model, supported effort and short rationale. Provide a compact, self-contained, copyable launch prompt for the next ready session; blocked and deferred sessions state activation conditions instead. Use the public model-selection guidance and relevant private context to recommend verified available model/client/effort combinations, respecting the user’s provider and rotation preferences. Disclose unknown capability or availability. Put model and effort outside the prompt so the user can configure the session first.

Use GitHub issues for adopted work within publication authority; keep tentative exploration in conversation or an explicitly requested planning document, without speculative issue trees. Read the shared work-record policy when starting tracked work, adopting work, or making a handoff. Project exceptions take precedence; identify one authoritative execution record. Keep issue bodies current by replacing obsolete content, not stacking status updates. Children hold the actionable outcome, remaining work, blockers, completion criteria and essential evidence links. Parents hold one row per child, actual remaining gates and one next ready prompt; children link to it. Reference shared procedures instead of copying them; keep durable design and detailed evidence in appropriate existing docs. Use comments for significant decisions or new evidence, not body archives or routine logs. A fresh reader must see what remains, what blocks it and what finishes it without historical updates.

Before reporting completion, closing a child issue, or handing off tracked work, and after scope, prerequisite or accepted-source changes, reconcile the owner, parent's table, gates and next ready prompt, and affected dependents under the policy. Name the parent and require reconciliation and read-back in the prompt. Remove obsolete prompts; blocked or deferred work states activation conditions. Closeout records the accepted result or deferred/superseded disposition, evidence, material limits and owner of unfinished work. At requested session boundaries, use `handoff` to record actual evidence and uncertainty in the existing owner.

For code-delivery issues, create and link a PR within existing publication authority and keep the issue open until required results are integrated into main or the project's designated integration branch and acceptance checks pass. Intermediate children may close at their agreed boundary only with remaining integration tracked in the parent. Apply the work-record closeout procedure and any express user override.

After a merge in authorized work, return the session's checkout to the actual merge target and update it from the correct remote using a fast-forward only. This includes merges performed by the user during the active task and work without a tracked issue. Respect explicit instructions to remain elsewhere. Read and follow the shared work-record policy's merge checkout closeout procedure: verify the merge, preserve local work, and report the final branch, working-tree state and synchronization status, including any blocked closeout step.

Keep private infrastructure and deployment details exclusively in infrastructure-owned records, never in product, library or other non-infrastructure repositories—covering source code, configuration, docs, specs, examples, test fixtures, CI, generated artifacts, commit messages, issues, PRs and comments. In non-infrastructure repositories, use portable configuration interfaces, generic secret or variable names, synthetic examples (such as `example.com`) and portable verification evidence. Never write real private domains, IP or network addresses, internal host, service or cluster names, topology, deployment inventory, infrastructure repository references, live deployment logs, personal workstation paths or confidential matching rules there; when a live deployment exposes a bug, bring back only a sanitized reproduction.

Use the installed private-context pointer for relevant personal facts and preferences; read its topic index before loading details. Missing context stays unknown. Ask one consequential question at a time and save confirmed updates through the private tool. Keep inventories and personalized generated reports outside shared repositories and work records; selected model and effort recommendations may be shared without their private access rationale.

## Terminal and Git hygiene

Invoke one command per shell call so permission and prefix-based approval rules can match each action cleanly. Avoid `&&`, `;` (except short read-only checks in one SSH call below), `||`, `for` loops, command substitution (`$(...)`), variable expansion (`$VAR`), process substitution (`<(...)`), shell redirection (`>`, `>>`, `<`), and inline waits (`sleep`, `timeout`).

- **Lookup, then act:** run target discovery first, then issue one plain call per target with literal names.
  - Bad: `for p in $(kubectl get pods -l app=worker -o name); do kubectl exec "$p" -- id; done`
  - Good: run `kubectl get pods -l app=worker -o name` first; then run separate calls such as `kubectl exec pod/worker-a -- id` and `kubectl exec pod/worker-b -- id`.
- **Separate Git steps:** run `git fetch`, `git switch`, `git add`, `git commit`, and `git push` as separate calls.
  - Bad: `git add README.md && git commit -m "Update README" && git push`
  - Good: run `git add README.md`, then `git commit -m "Update README"`, then `git push`.
- **Separate mutate, wait, and check:** run the mutation, wait outside the shell (or report when a user/tool timer is needed), then run each status check separately.
  - Bad: `kubectl annotate pod worker-a note=check && sleep 10 && kubectl get pod worker-a`
  - Good: run `kubectl annotate pod worker-a note=check`, wait between calls without `sleep`/`timeout`, then run `kubectl get pod worker-a`.
- **Multi-line PR or comment bodies:** write the text to a task-specific temporary file using your file-write tool (or a separate plain file-creation step when no file-write tool is available), pass `--body-file <path>` in a separate command, and remove the file afterward when appropriate.
  - Bad: `git push && gh pr create --title "Fix" --body $'Summary\nDetails'` or `gh pr create --body-file <(printf ...)`
  - Good: write `/tmp/<topic>-pr-body.md`, run `git push`, then run `gh pr create --title "Fix" --body-file /tmp/<topic>-pr-body.md`.
- **One host per SSH call:** put each host in its own `ssh` call and never chain mutating commands inside a remote command string. Short read-only checks on the same host may stay together (separated by `;`) in one remote string to avoid extra round trips.
  - Bad: `ssh node-a.example.com "systemctl restart app && systemctl status app"`
  - Good: run `ssh node-a.example.com "systemctl restart app"`, then `ssh node-a.example.com "systemctl status app"` (and separate calls for `node-b.example.com`).
- **Pre-flight checks:**
  - Branch from remote refs with `--no-track` (`git switch --no-track -c topic-branch origin/main`, running `git fetch` separately first if the remote ref may be stale) so the new branch does not accidentally track the base branch.
  - Query resource names, column names, and repository branch/hook rules once before mutating rather than guessing and retrying.
  - Do not probe paths already known to be hung or dead (for example, avoid `[ -d /mnt/stale ]` before `umount -l /mnt/stale`).
