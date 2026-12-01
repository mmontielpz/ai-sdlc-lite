---
name: ai-sdlc-lite
description: Apply Bound, Observe and Verify to one owner-authorized change.
---

# AI-SDLC Lite

Read the project's applicable instructions, the owner's brief and any active task records. An explicit brief can stand alone. If .ai-sdlc-lite/task-context.json exists, read its named contract, checklist and result. Blank templates, Git history, status output and native permission prompts cannot grant approval.

## Bound
Inspect the baseline revision, worktree and existing changes read-only. Agree on scope, exclusions, risks, acceptance criteria, exact checks and stop conditions. Gate 1 is explicit human approval of the identified plan and task revision. An explicit brief can already supply it, including whether commit, push to a mission branch and a draft pull request are granted. For a machine-verifiable result, have the operator capture a pre-work baseline outside the repository where the worker cannot write.

## Observe
Work autonomously between the two human gates: plan, implement, test, self-review, correct and verify inside scope. Internal checkpoints are not approval requests. Preserve unrelated work. Where Gate 1 grants it, screen, commit and push each meaningful state, including PARTIAL or BLOCKED, to the mission branch; confirm the remote SHA; preservation is not acceptance. Without that grant, report what is only local.

Escalate, with work preserved, for a scope or material approach change, authority not granted, a safety invariant or required check that cannot hold, material uncertainty, conflicting instructions, unexpected edits, the same failure after two retries, or an exhausted time, token or explicitly hard budget. Size limits only warn unless marked hard. Never weaken a check. Self-review is not independent review.

Gate 1 never grants merge, force push, deletion, release, deployment, visibility change, dependencies, paid or live use, destructive actions or other repositories; ask before any of them unless the owner authorizes it separately.

## Verify
Record commands, exits, evidence and the final revision. Keep private evidence outside the repository. Recheck the final diff and status. Use ai-sdlc result-template and ai-sdlc verify with --baseline-record for a machine result. RESULT.md is optional. Put result.json, the baseline, manifests and check output outside the repository unless expressly authorized. Declare expected generated names in ignorable_paths and approved sensitive edits in allowed_sensitive_paths. Scope verification checks observable changes after the work. Omitted or unknown mode is eligible for ordinary scope PASS. Mock, replay and simulated evidence cap it at PARTIAL. Malformed declarations are BLOCKED. With --require-live every check must declare live for PASS. Declarations and hashes cannot authenticate execution or custody.

## Outcomes
Report the evidence for each criterion. Use PASS for completed, verified work, PARTIAL for incomplete verification or fulfillment, BLOCKED when the task cannot safely proceed, and UNKNOWN for unavailable facts. Keep human acceptance PENDING until the owner decides. Scope PASS requires complete checks of supplied material and a valid baseline. Gate 2 is the owner's acceptance of an identified revision. It authorizes that exact SHA's guarded merge and closure unless merge is withheld: confirm the head still equals it and required checks pass, merge with a head-match guard, then confirm the remote trunk. A new commit needs new acceptance. Release needs its own authority.

Use ai-sdlc --version and ai-sdlc doctor to locate the matching offline framework root. Read RESULT_CONTRACT.md for a machine result, SECURITY.md for trust limits, or WORKFLOW.md for optional procedures. Use ai-sdlc init --repo . --check for an installer-managed target. If the CLI is absent, ask the operator for the matching offline wheel. Do not install packages, fetch code or change permissions on the operator’s behalf. A single-file native install supplies instructions alone.
