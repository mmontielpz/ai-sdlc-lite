---
name: ai-sdlc-lite
description: Apply Bound, Observe and Verify to one owner-authorized change.
---

# AI-SDLC Lite

Read the project's applicable instructions, the owner's brief and any active task records. An explicit brief can stand alone. If .ai-sdlc-lite/task-context.json exists, read its named contract, checklist and result. Blank templates, Git history, status output and native permission prompts cannot grant approval.

## Bound
Inspect the baseline revision, worktree and existing changes read-only. Agree on scope, exclusions, risks, acceptance criteria, exact checks and stop conditions. Gate 1 is explicit human approval of the identified plan and task revision. An explicit brief can already supply it. For a machine-verifiable result, have the operator capture a pre-work baseline outside the repository where the worker cannot write.

## Observe
Perform approved, reversible steps autonomously. Preserve unrelated work. Stop affected work for scope growth, instruction conflicts, unexpected edits, or a required check that cannot be completed within scope. Ask before destructive actions, publication, integration, paid services or other external effects unless already authorized for that action.

## Verify
Record commands, exits, evidence and the final revision. Keep private evidence outside the repository. Recheck the final diff and status. Use ai-sdlc result-template and ai-sdlc verify with --baseline-record for a machine result. RESULT.md is optional. Put result.json, the baseline, manifests and check output outside the repository unless expressly authorized. Declare expected generated names in ignorable_paths and approved sensitive edits in allowed_sensitive_paths. Scope verification checks observable changes after the work. Omitted or unknown mode is eligible for ordinary scope PASS. Mock, replay and simulated evidence cap it at PARTIAL. Malformed declarations are BLOCKED. With --require-live every check must declare live for PASS. Declarations and hashes cannot authenticate execution or custody.

## Outcomes
Report the evidence for each criterion. Use PASS for completed, verified work, PARTIAL for incomplete verification or fulfillment, BLOCKED when the task cannot safely proceed, and UNKNOWN for unavailable facts. Keep human acceptance PENDING until the owner decides. Scope PASS requires complete checks of supplied material and a valid baseline. Gate 2 is the owner's acceptance of an identified revision. Release and merge need their own authority.

Use ai-sdlc --version and ai-sdlc doctor to locate the matching offline framework root. Read RESULT_CONTRACT.md for a machine result, SECURITY.md for trust limits, or WORKFLOW.md for optional procedures. Use ai-sdlc init --repo . --check for an installer-managed target. If the CLI is absent, ask the operator for the matching offline wheel. Do not install packages, fetch code or change permissions on the operator’s behalf. A single-file native install supplies instructions alone.
