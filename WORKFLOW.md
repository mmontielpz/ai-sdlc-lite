# Working with AI-SDLC Lite

Use one bounded task at a time. This guide helps a human and an agent navigate the process; the canonical contracts remain [AGENTS.md](AGENTS.md), [TASK.md](TASK.md), [CHECKLIST.md](CHECKLIST.md), [RESULT.md](templates/RESULT.md), and [RESULT_CONTRACT.md](RESULT_CONTRACT.md). See [README.md](README.md) for BOV, lifecycle concepts, and outcome definitions. Preserve existing project instructions and work when adopting the process.

## Daily workflow at a glance

`Gate 1 (authorize) -> implement, test, self-review, correct, push -> verify -> Gate 2 (accept SHA) -> merge and close`

Two ordinary human decisions; internal checkpoints are automated controls ([autonomy between the two gates](#autonomy-between-the-two-gates)).

1. **Gate 1:** the owner approves the mission, scope, constraints, checks and the authority granted. An explicit brief can be plan and approval together; ask first only when it is materially ambiguous.
2. **Baseline (required for `PASS`):** before edits, capture `ai-sdlc baseline --repo . --out /outside/baseline.json` once: by the operator, or by the agent when delegated (then it is unauthenticated).
3. **Work:** implement and check inside scope, correcting defects without further approval. Keep evidence outside the repository.
4. **Verify:** run `ai-sdlc verify --repo . --result /outside/result.json --baseline-record /outside/baseline.json` (add `ai-sdlc seal` + `--evidence-manifest` when hash sealing is required) and the agreed checks on the final revision.
5. **Gate 2:** report one handoff and stop. The owner accepts or rejects the identified revision.

- **Lightweight delivery-boundary mode:** For small self-contained changes where full ceremony is unnecessary, use `ai-sdlc baseline` → bounded work → `ai-sdlc result-template` → `ai-sdlc seal` (optional) → `ai-sdlc verify` while keeping Gate 1 approval and Gate 2 human acceptance intact.

## Autonomy between the two gates

| Control | Grants | Never grants |
| --- | --- | --- |
| Gate 1 | In-scope edits, checks and self-correction; commit and ordinary push to the named mission branch and a draft pull request, where the brief lists them; the stated budget | Merge, force push, deletion, release, deployment, visibility change, dependency, paid or live use, destructive action, other repositories |
| Gate 2 | Acceptance of one exact SHA, and its guarded merge and closure unless the owner withholds merge | Release, deployment, or any later commit |
| Automated controls (CI, scope verification, secret screen, budget warning, push confirmation) | Nothing: they stop or inform | Acceptance |

Authority not written in Gate 1 is not granted. Proceed without asking on planning, implementation choices in scope, tests, defects the agent introduced and documentation. Escalate, with the work already preserved, for: a scope or material approach change; authority not granted; a safety invariant or required check that cannot hold; uncertainty that changes the outcome; conflicting instructions; the same failure after two retries; or an exhausted time, token or explicitly hard budget. Size limits only warn unless Gate 1 marks them hard. Never weaken a check.

At each meaningful state, and before any stop, screen, commit and push where granted, then confirm the remote SHA with `git ls-remote`. Keep PARTIAL, BLOCKED and rejected work. Before handoff, read the full diff against every criterion, test risky behavior with a negative case, and fix what fails. Self-review is not independent review; require separate review only when Gate 1 names it for the risk. Widen Gate 1 grants only by owner decision for a project, from accepted missions. Git, CI and files carry the state, so any provider or a new session can resume.

## Evidence custody and result artifacts

- **`result.json` vs `RESULT.md`:** `result.json` (`ai-sdlc-lite-result/1`, defined in [RESULT_CONTRACT.md](RESULT_CONTRACT.md)) is the machine-verifiable contract checked by `ai-sdlc verify`. Mandatory fields are `schema`, `task_id`, `baseline_sha`, `baseline_dirty_paths`, `allowed_paths`, `modified_paths`, `verification`, and `claimed_status`; `modified_paths` and `verification[].exit_code` must reflect observed evidence. `RESULT.md` is optional human-readable documentation.
- **External custody:** Store `baseline.json`, `manifest.json`, `result.json`, and command output (`out.txt`) outside the repository (unless explicitly allowed). Files created inside the repository count as workspace changes, and `ai-sdlc baseline` refuses to write inside the repository.
- **Baseline & ignored files (`PARTIAL`):** `--baseline-record` cross-checks `baseline_sha`, `baseline_dirty_paths`, and `baseline_ignored_paths` against the recorded pre-task state. A pre-existing dirty file that is unchanged since the record (content, index entry, executable bit, symlink target) stays `PARTIAL` rather than `BLOCKED` even outside `allowed_paths` (for a file Git does not track, only with `--hash-untracked` on both commands, because untracked contents are otherwise not read); any change to it, or a record that cannot prove it unchanged, is `BLOCKED` (see [RESULT_CONTRACT.md](RESULT_CONTRACT.md)). Without `--baseline-record` the outcome is at most `PARTIAL` (`baseline_record_missing`). The record is not authenticated: it is trustworthy only if the agent could not write it. Declare expected ignored build/cache artifacts in `ignorable_paths` (e.g. `**/__pycache__/**`, or `website/dist/**` for a build that rewrites hash-named files there); anything not declared is `BLOCKED` as `ignored_path_unapproved`. `result-template --baseline-record` prints the directories that already hold ignored files at baseline to help choose them.
- **Sensitive paths & unverified claims:** Test files and governance files (`AGENTS.md`, `.github/`, etc.) require explicit approval in `allowed_sensitive_paths`; `allowed_paths` alone is insufficient. Missing required evidence blocks verification. A scope PASS records the verifier’s checks on the supplied material. Command execution and custody require separate evidence.

## Deliver one useful increment

With an AI Coding Agent, choose the smallest useful vertical slice: one observable outcome carried through the relevant behavior, implementation, and checks. Keep one authoritative task brief and one result record; link them from issues and reviews instead of copying their contents. Reuse relevant context and verification evidence when it still applies to the identified snapshot; recheck affected evidence after changes.

Apply Bound → Observe → Verify within each slice, then use user or reviewer feedback to choose the next slice. Keep checks proportionate to risk and maturity without weakening agreed criteria. Optimize for Outcome first, Time second, Tokens third; avoid infrastructure or documentation that does not help deliver or assess the slice.

A technically verified PoC, Prototype, or Pilot is not automatically production-ready. State the maturity and limits of the delivered increment. Production readiness is a separate decision about its intended use; technical PASS and human acceptance of the increment do not establish it or authorize deployment. This distinction adds no mandatory phase or approval gate.

## Minimum Sufficient Engineering

Use the least that reliably does the job, without weakening correctness, safety, recoverability or human authority. This extends [Deliver one useful increment](#deliver-one-useful-increment) and adds no phase, record or gate.

- **KISS, YAGNI, DRY; avoid over-engineering:** the simplest design that meets the agreed criteria, one source of truth, and reuse of existing tools. Add framework or project code only after real use shows that plain Git and existing automation are insufficient.
- **Deterministic first:** where a script, test or tool can decide, run it before spending model reasoning.
- **Minimum sufficient testing:** choose checks by risk and impact: fast local checks, impact-based regression, full regression in CI, qualification when required. Never remove or silently skip a check to save time; agreed checks still apply.
- **Minimum sufficient reporting:** state the outcome, evidence links, limits and next decision. Link instead of copying; keep unavailable facts UNKNOWN.
- **Zero local-only work at checkpoints; preservation is not acceptance:** push each checkpoint where Gate 1 grants it, otherwise say what exists only locally. A pushed branch, draft pull request or passing check grants no merge, release or Gate 2 approval.

## 1. Bound the task

The human states the objective, scope, exclusions, constraints, and observable acceptance criteria in the active task contract or an explicit mission brief. Identify its revision and the exact task/result paths. Blank template fields grant no authority.

Ask the agent to inspect instructions, repository status, baseline revision, relevant files, and existing checks without editing. The agent proposes a small design, implementation steps, exact verification commands with expected outcomes, risks, and stop conditions. If no suitable check exists, agree on a repeatable check first.

Suggested request:

> Read the applicable repository instructions and the named task contract. Inspect without editing, preserve existing changes, and report the baseline, proposed plan, exact checks, risks, and stop conditions. Stop before implementation unless this revision and plan already have explicit approval.

### Optional project and visual context

Use existing project instructions and the active task for project-specific context; the Skill and on-demand framework documents provide process guidance, not product requirements. For UI work, optionally name approved brand guidelines, assets, screenshots or design references in that same task, with observable visual acceptance criteria. No new document or approval gate is required.

Inspect only authorized references and cite the source and revision for brand-specific claims. If references are unavailable or conflict, report the gap rather than inventing brand rules. Distinguish source observations and design inferences from runtime or visual verification; report viewport, checked behavior and evidence for visual checks, and leave untested appearance or usability claims unverified. Reuse already retrieved context and preserve project assets unless their modification is explicitly in scope.

### Read-only reconnaissance

Bound the questions, approved sources or paths, and exclusions before retrieving content. Read-only access can still expose sensitive information. Exclude credentials, production-derived personal information, data exports, raw transcripts, and sensitive historical handoffs; linked archives are not automatically in scope.

- Start with minimal revision and path metadata, then applicable project instructions and only the content needed for the approved questions. Do not execute project scripts or tests as part of inspection unless authorized.
- Reuse content already retrieved for the same repository, revision, path or endpoint. Filter that content before fetching it again. Batch independent approved reads; avoid broad recursive content dumps. Record a reason for a repeat read, such as a failed retrieval or changed revision.
- Integrate repository instructions and retain stricter project checks. A repository Git convention does not independently authorize a commit. Surface material conflicts and stop affected work instead of overriding requirements. BOV authorization defines task authority; repository instructions add project requirements; CLI permissions control tool prompts; sandbox or service restrictions constrain actual access. See [bounded autonomy](#bounded-autonomy-and-operational-permissions).
- If sensitive material appears, stop affected reading. Do not reopen, quote, or copy its contents into evidence. Report a sanitized incident category and request an owner decision before continuing that affected work.
- Label findings as source observations, inferences, or untested claims. Code inspection alone does not verify runtime behavior, UI appearance, responsiveness, or usability.

Reuse the existing [RESULT.md evidence fields](templates/RESULT.md#acceptance-evidence--verify) for sanitized source/revision references, commands, retrieval justifications, permission observations, and limitations. State the counting window for prompts or repeated reads; incomplete screenshots are not a complete session count. Keep unavailable timing and usage UNKNOWN using the existing [measurement guidance](#outcome--time--tokens). These practices use the existing approval boundaries and stop conditions.

## 2. Approve the plan

The human explicitly approves the identified task revision and plan. Record the approval reference. An approved mission brief may serve as the contract; do not ask the human to repeat approval that already covers the work. Resolve instruction conflicts before affected implementation. Suggested decision:

> I approve task <ID>, revision <revision>, its scope, constraints and checks. Work autonomously within them; commit and push to <mission branch> and keep a draft pull request; stop at Gate 2. No merge or release.

## 3. Observe implementation

The agent implements only the approved scope and records actual changes, check attempts, failures, and limitations in the named result record. Stop affected work for scope growth, material approach changes, conflicting instructions, unexpected changes to files needed for editing, unavailable required permissions, or verification that cannot be completed within the approved plan. Preserve evidence and obtain a revised decision instead of weakening checks.

### Timeboxed BOV micro-cycles

Optional: use only when Gate 1 asks for timeboxing. Each cycle then has one objective and one check, with a default target of **3 minutes** and a maximum of **5 minutes per cycle** (the task may set shorter ones and states its total budget). One initial human plan approval covers all in-scope micro-slices. Record this checkpoint in the existing [result fields](templates/RESULT.md), measuring time from recorded boundaries or UNKNOWN; do not send it as a request:

```text
MICRO-SLICE: N
ELAPSED: measured / UNKNOWN
STATUS: PASS / PARTIAL / BLOCKED
CHANGES: files affected
VERIFICATION: evidence
NEXT: next bounded action
RISKS: new or unchanged
```

Timing is **advisory**, not an enforced timeout, unless the execution tool provides and verifies that enforcement. At a budget boundary, do not start more work under it; keep outstanding work PARTIAL or BLOCKED, and do not kill a running operation in a way that corrupts files or leaves uncontrolled children.

With or without timeboxing, stop after **two unsuccessful retries of the same failure**: the original attempt plus two retries is three failed attempts. Record each; do not reset the count or rerun an unchanged failing command without a reason. Do not weaken agreed checks to fit a budget. Final human delivery acceptance remains separate and PENDING until explicitly given; no merge, deployment or release is implied.

## Zero-friction defaults for small tasks

A plain developer request can serve as the bounded task. A missing `.ai-sdlc-lite/task-context.json` never blocks work. Before proposing edits, confirm the workspace is writable (the installer reports `WRITE PREFLIGHT`); if read-only, report that instead of proposing edits. For small tasks, chat-only result reporting is the default; use RESULT.md when the user asks or the task needs a durable record. One BOV plan approval covers in-scope work; native provider permission prompts are a separate control and are not BOV approvals. Safety boundaries are unchanged.

## Authority, context and checkpoint

**Authority per concern.** Keep one source of truth per concern: vision and roadmap, decisions, operational state, the authorized task (`TASK.md`), results and evidence (`RESULT.md`), and qualification status. Do not copy decisions or status into other files; point to the authority and date any summary. Git is authoritative for technical repository state. `TASK.md` and explicit approval evidence are authoritative for authorized scope and gate decisions. A commit, `ai-sdlc status` output or a checkpoint never grants authorization.

**Context loading (progressive).** At session start load only the project's own instructions, the installed Skill entry, the checkpoint if one exists, and `ai-sdlc status`; load the active `TASK.md` and `RESULT.md` when a task exists. Load on demand: sections of this workflow (reconnaissance, micro-cycles, bounded autonomy), [RESULT_CONTRACT.md](RESULT_CONTRACT.md) when writing `result.json`, [SECURITY.md](SECURITY.md) for permission questions. Treat the roadmap, qualification and decision history, changelog and earlier task records as historical and read them only when the task needs them. The framework files bundled under the Skill are reference material, not required reading. Keep framework methodology, project instructions, active task context and historical evidence separate.

**Checkpoint (optional for small tasks; use it for multi-session or interrupted work).** When work is on a pull-request branch, pushed commits and the pull request description replace this file. A replace-in-place Markdown file of at most 50 lines, by default `.ai-sdlc-lite/CHECKPOINT.md` in the project, with these fields: as-of date (do not copy branch or HEAD; run `ai-sdlc status`); pinned baseline SHA; last verified base (the SHA the work was verified against plus the task id, never the hash of the commit that contains the checkpoint); active task (id, revision, `TASK.md` path); gate states copied from the approval evidence; blockers; pending decision IDs; the next authorized action in one sentence; references. It holds pointers only, never decisions, qualification results or history (history lives in Git). Update it at a gate decision, an interruption or hand-off, and when a blocker or pending decision changes. A checkpoint update is a change like any other: list the file in the task's allowed paths and verify it. Do not update it after Gate 2 to avoid verification; use a separate scoped task. On resume read the checkpoint, `TASK.md`, `RESULT.md` and `ai-sdlc status`; if they disagree, Git and the approval evidence win and the checkpoint is rewritten.

**Evidence dimensions (not gates).** When the plan is approved, declare which apply: IMPLEMENTED (the change exists), VERIFIED (the stated checks ran; say who ran them), INTEGRATED (it works in its real composition, such as the installed package or the merged branch), VALIDATED (real-world behavior confirmed in the intended environment), HUMAN ACCEPTED (the explicit Gate 2 decision). Small tasks default to IMPLEMENTED, VERIFIED and HUMAN ACCEPTED; the others are NOT APPLICABLE with a reason unless the plan says otherwise. Per-dimension outcomes are PASS, FAIL, PARTIAL, BLOCKED, NOT RUN, UNKNOWN or NOT APPLICABLE; the task outcome stays PASS, PARTIAL or BLOCKED. Never upgrade historical evidence retroactively.

## Bounded autonomy and operational permissions

Three controls are distinct: **BOV authorization** approves the task revision, scope, plan, and checks; **CLI permissions** determine which tool requests can run without another operational prompt; **sandbox enforcement** restricts actual filesystem, network, and command access. A prompt or Skill does not enforce those restrictions. Granting a tool permission does not expand task scope, and blocked access does not authorize a bypass.

Use the narrowest supported permissions for the approved work. Operators may choose invocation-scoped options without changing global settings; the framework does not configure permissions automatically.

| Client | Operational controls and limits |
| --- | --- |
| Codex | For an operator-started local session, `--sandbox workspace-write --ask-for-approval on-request` retains sandboxing while supporting routine workspace work. It does not enforce a task's individual file allowlist or guarantee zero prompts. Managed host policies may override available choices. See the [official CLI reference](https://learn.chatgpt.com/docs/developer-commands?surface=cli). |
| Copilot CLI | Narrow invocation-scoped `--allow-tool` rules can reduce repeated prompts. Version 1.0.109 help supports `write(absolute-path)` for individual edit-tool targets; these rules do not constrain shell commands. Broad shell or interpreter rules may permit more than the intended test. Repository “remember” choices can persist settings; avoid them when only session authority is intended. Tool permissions do not establish that an OS sandbox is enabled or available. See [tool permissions](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/configure-copilot-cli) and [local sandboxing](https://docs.github.com/en/copilot/how-tos/cloud-and-local-sandboxes/using-local-sandboxing). |

Restrict opt-in rules to explicitly authorized files and exact reviewed verification commands for the approved task. Do not grant repository-wide writes, broad interpreter or shell access, use unrestricted allow-all modes, or disable sandboxing to remove prompts. Global settings changes require separate explicit authorization. Native CLI prompts may remain even with a narrow profile; do not claim they can always be eliminated. Required operational prompts are separate from the two BOV human decisions; no new workflow gate, global configuration, or mandatory tooling is introduced.

## Operating two agents: setup, delivery, handoff and recovery

For internal experimental use with Claude Code, and with Codex observationally (no support or qualification claim). These steps use existing files and commands. They were rehearsed offline and then observed once, on one synthetic task, with Claude Code 2.1.332 and Codex CLI 0.172.0 on Linux (2026-11-30); that is an observation, not a qualification.

### Set up a project once

1. Use a standard clone, not a linked worktree: a linked worktree keeps Git metadata outside the project, which sandboxes and `ai-sdlc delivery` do not handle.
2. Install the Skill for each agent used: `ai-sdlc init --repo . --target claude-code --apply` and, for Codex, `--target agents`.
3. **Commit the installed Skill files, or list them in `.git/info/exclude`, before the first baseline.** Left untracked, they count as unapproved changes to governance paths and verification is `BLOCKED`.
4. Keep baselines, results, evidence and experience records outside every Git work tree.

### Start and verify a task

1. The operator captures `ai-sdlc baseline` **once**, before the first edit. Every later session and agent verifies against that record. Never recapture after work started: with uncommitted partial work the new record cannot give `PASS`, and after a commit it can pass while leaving that work out of the comparison.
2. List the checkpoint file in `allowed_paths` unless it is excluded from Git before the baseline.
3. The agent sets `execution_state` to `in_progress` first and `complete` last.
4. Verification is independent only when someone other than the implementing agent re-runs the required checks and `verify` and reads the diff. A second agent's review is recorded as such; it is not an independent person.

### Hand off, interrupt, resume

| Situation | Outgoing session | Incoming session |
|---|---|---|
| Planned handoff | update the checkpoint; leave changes in the working tree or commit only if authorized; stop | as below |
| Usage limit announced | same, with what is done, what is missing and the next action | wait, or hand off; a new provider is a new attempt |
| Abrupt stop | nothing can be assumed | trust Git and the approval evidence over the checkpoint; rewrite the checkpoint |

State in the handoff which approval the successor works under. A step limit written into the checkpoint (for example "do not do the last part yet") binds the successor, which should stop and ask. `verify` cannot tell that work was interrupted: it relies on `execution_state` in the result, so whoever writes the result must not declare unfinished work `complete`. An agent that cannot read the baseline record should say so; the operator runs `verify`.

Incoming session, same or other provider: read `AGENTS.md`, `TASK.md`, the checkpoint and `RESULT.md`; run `ai-sdlc status`, `git status` and `git diff` against the baseline commit; confirm the Gate 1 approval covers this task revision; continue only inside it. Never reset, clean or discard partial work without the owner. Run only one writing session per clone. Resuming the same provider session (`claude --resume`, `codex resume`) is optional and never replaces these reads. Interrupted work stays `BLOCKED` (`incomplete_execution`) until completed and checked.

### Deliver an exact commit

1. Verify, then commit on a topic branch (authorized only by the brief).
2. Push the identified commit, not a moving name: `git push origin <sha>:refs/heads/<topic>`; confirm with `git ls-remote origin refs/heads/<topic>`.
3. Open the pull request and wait for required checks on that SHA.
4. After Gate 2 accepts that SHA, confirm the head still equals it and required checks pass; then, unless merge was withheld, run `gh pr ready <number>` and `gh pr merge <number> --merge --match-head-commit <sha>`, confirm the remote trunk contains it and record closure on the pull request. Delete a branch only through an existing repository setting or when Gate 2 says so. Any new commit needs renewed verification and acceptance. Where the trunk cannot be protected, these checks are guards, not enforcement.

Use the provider's native credential handling. Never paste tokens into prompts, files or command lines. Prefer a credential limited to the one repository where one is configured; otherwise treat each push as account-wide authority and keep the protected branch rules on.

### Codex permissions

Observed with `codex sandbox` on Codex CLI 0.172.0, Linux, without a model session:

- The plain workspace profile cannot write `.git`, so `git add` and `git commit` fail.
- A profile that adds `.git` write access, with hooks and config read-only, allows commits; writes outside the project stay refused.
- With the network proxy that enforces a domain allowlist, the sandbox cannot reach a desktop keyring, so `gh` returns HTTP 401. With the proxy off, authentication worked but the domain allowlist was **not** enforced.

Keep the proxy and sandbox on, and run push and pull-request commands on the host through a native approval prompt (or run them yourself). The launch below changes no settings file; whether an interactive session applies it the same way is not yet verified. Replace `$REPO` with the absolute project path.

```bash
codex -C "$REPO" -a on-request \
  -c "permissions.asl={extends=\":workspace\",filesystem={\"$REPO/.git\"=\"write\",\"$REPO/.git/hooks\"=\"read\",\"$REPO/.git/config\"=\"read\"},network={enabled=true,domains={\"github.com\"=\"allow\",\"api.github.com\"=\"allow\"}}}" \
  -c 'default_permissions="asl"' -c features.network_proxy=true
```

For non-interactive runs, `codex exec` was observed with the user configuration ignored (`--ignore-user-config`), approval `never`, and a permission profile that extends `:workspace`, keeps `.git` read-only and sets `deny` on sensitive home paths. Pass the same options to every `codex exec resume`; the resumed turns recorded the same policy and refused denied paths. That profile still leaves temporary directories writable, and paths it does not list stay readable.

With `.git/config` read-only, push without `-u`. Approve only the exact command shown; do not approve broad `git`, `gh` or shell prefixes. A managed policy may override these options.

### Claude Code permissions

Start in the project clone with the default or `acceptEdits` permission mode and allow the exact verification commands for that session (`--allowedTools`). Do not use `bypassPermissions`. Delivery uses the host's Git credential helper.

## 4. Verify and hand off

Run the agreed checks against the final implementation snapshot. Record exact commands, working directory, environment, exit codes, and relevant output. Distinguish baseline, final, reused, and not-run evidence. Recheck affected evidence after further implementation changes. Map evidence to every acceptance criterion, inspect the final diff and status, and use [CHECKLIST.md](CHECKLIST.md).

Report PASS, PARTIAL, or BLOCKED using the README definitions. Report unavailable facts and measurements as UNKNOWN. Keep elapsed time, retries, observed token categories, billed units, and actual monetary cost separate with sources and measurement windows. Do not infer charges from tokens.

By default, report the evidence and identified delivery snapshot, leave human acceptance PENDING, and stop without an interactive acceptance prompt. The human separately accepts or rejects the identified reviewed snapshot. Retain an explicit acceptance checkpoint when requested by the owner or required by project policy for high-risk delivery. This changes the reporting interaction, not who can accept the work; silence and technical PASS never imply acceptance. Technical PASS and acceptance do not authorize commits, pushes, merges, deployment, publication, tags, paid services, dependencies, or destructive operations beyond the active authorization. Record Deploy as not performed when unauthorized and identify remaining Maintain work or why none is needed.

## Outcome / Time / Tokens

Reuse the existing [RESULT.md fields](templates/RESULT.md#observations). Measurement is optional; missing or unreliable attribution is UNKNOWN, never an assumed zero. Do not delay delivery to build collection infrastructure or add an approval gate.

- **Outcome first:** record delivered behavior, criterion evidence, technical result, and limitations against the checked snapshot. Reuse evidence that still applies and recheck affected evidence after changes. Human acceptance remains separate.
- **Time second:** define the window explicitly. Full task elapsed time runs from before the task prompt through completion of the final delivery response, including planning, approval waiting, implementation, checks, and reporting; exclude fixture preparation or label a different window. The operator captures boundaries outside the agent's response. If only part is observed, label that interval; full delivery time remains UNKNOWN. Elapsed time is not active agent time or human effort; report those only when separately measured.
- **Tokens third:** use reliable native observations with source, categories, session identity, and start/end boundaries. Label task usage separately from session totals. Subtract counters only when established as cumulative for the same uninterrupted session and task window; counter resets, mixed activity, or missing boundaries make task usage UNKNOWN. An agent cannot include its unfinished final response in a complete usage claim.

Record retries separately by named operation, retaining failed attempts. Keep provider-billed units and actual monetary cost separate from tokens, session totals, and retries; each needs its own source and covered window. Do not infer charges from tokens, reconstruct unavailable historical measurements, or claim development acceleration or savings from a single slice.

When observable, record wall-clock elapsed time, observed active execution intervals and human waiting intervals separately in the existing result fields. Name each interval and source; do not infer active execution by subtracting unknown waiting, or count unobserved work as active. Record native CLI permission prompts separately from BOV plan-approval prompts, with categories and counting boundaries. A complete observed window is required to report zero prompts; missing or partial observations are UNKNOWN. No extra instrumentation is required. Report checkpoints at micro-cycle boundaries, not as approval requests; reuse still-valid evidence and avoid redundant checks.

For native permission counts, cite a complete operator-maintained count or CLI trace that includes the permission UI. The agent's tool results or lack of visible prompts are not reliable evidence of zero: operational confirmations may occur outside its context. If only partial operator observations exist, label them as partial and leave the complete count UNKNOWN. Keep those observations separate from BOV approval counts; do not reproduce sensitive transcripts.

For pilot measurement (time to accepted task, corrective interventions, rework cycles, tokens and provider-reported cost, instruction conflicts) use the Observations rows of `RESULT.md`. Record unsuccessful, blocked, abandoned and rejected tasks too, with their terminal status, and read efficiency figures only together with verification and acceptance outcomes. See `docs/research/BENCHMARK_PROTOCOL.md` in the framework repository.

## Optional GitHub mapping

Use this mapping when the project works through GitHub. Local tasks use the same BOV controls without requiring an issue, branch, PR, or merge. Existing repository rules govern the collaboration steps and permissions.

| Step | BOV application |
| --- | --- |
| Task | Bound one slice with scope, criteria, checks, and an approved plan revision. An explicitly approved issue brief may supply the contract; a separate issue is optional. |
| Branch | Isolate the task from unrelated changes, identify the base revision, and preserve existing working changes. |
| Change | Implement the approved slice; record material decisions and stop for scope growth. |
| Tests | Run agreed checks against the final snapshot; record commands, outcomes, and limitations in the result record. |
| PR | Link the task and result; summarize the problem, resulting behavior, and remaining limitations. |
| Review | Inspect the diff and criterion evidence; the human explicitly accepts or rejects the identified snapshot. Recheck affected evidence after review changes. |
| Merge | Follow repository rules and explicit merge authorization for the target and reviewed revision. A merge does not authorize release or deployment. |
| Closure | After integration, synchronize the accepted revision with the canonical remote and record closure, or record a temporary exception with its reason and expiry. Closure is an operational postcondition, not a third human gate. |

### Repository-first lifecycle and closure

Order: authorized task or issue, Gate 1, scoped implementation, verification and review, Gate 2, integration, remote synchronization and closure. Gate 1 authorizes implementation. Gate 2 accepts the verified implementation and authorizes integration; it does not require an already merged pull request. Closure confirms that the integrated revision is synchronized with the canonical remote. A change accepted locally but not synchronized is not remotely closed, and after the repository-first transition it must not stay exclusively local indefinitely. Synchronization and publication still need their own explicit authorization.

A pull-request checklist is advisory and human-reviewed unless a mechanism enforces it. GitHub's approving-review count (zero for the current one-maintainer model) is separate from the human acceptance recorded at Gate 2. This is the AI-SDLC Lite project's own GitHub practice (see [CONTRIBUTING.md](https://github.com/mmontielpz/ai-sdlc-lite/blob/9d086d439af29f05a140f0dc69e59b2c35a1a37c/CONTRIBUTING.md)); the framework contracts do not require GitHub, and any Git platform with equivalent mechanisms satisfies them. Before starting work, verify the authorized baseline and recover context from the canonical records, never from earlier conversations.

Permission to implement does not imply permission to commit, push, or create a PR. The approved brief can explicitly authorize those actions together within scope; do not ask again for authority already granted. A Gate 2 acceptance of an exact SHA includes its guarded merge and closure unless the owner withholds merge; release remains separate. Repository permissions and required reviews/checks still apply; release authority remains separate. No GitHub CLI, CI, templates, or additional tooling is required by this mapping.

## Reuse and optional Skill

Preserve completed task/result records and evidence before reusing their paths. For task-specific paths, name them explicitly so the agent does not mistake root templates for the active task.

The reusable result source is [templates/RESULT.md](templates/RESULT.md); root RESULT.md may contain a historical execution report. Preserve its bytes and name a task-specific result path for new work. The task initializer uses the template from the offline framework root; existing task records keep their local result paths. Existing installed bundles and historical records are not automatically migrated.

The optional [ai-sdlc-lite Skill](.agents/skills/ai-sdlc-lite/SKILL.md) points agents to these documents. Explicit Codex invocation with `$ai-sdlc-lite` was demonstrated in the inspected session; [QUALIFICATION.md](QUALIFICATION.md) records the historical evidence and recovered scope incident. See the [README install steps](README.md#install) for setup and [compatibility and qualification](README.md#compatibility-and-qualification) for current provider limits. The Skill adds no authority or enforcement. No global configuration is required by this guide. The two human gates above remain unchanged.
