# Live smoke and handoff plan

**Update 2026-11-30:** the owner authorized this plan within its limits; it was run with changes recorded in `tasks/AI-SDLC-LITE-FREEZE-PREPARATION-001/RESULT.md`. The text below is the plan as proposed.

Nothing here may run without a separate owner authorization naming the revision, agents, versions and budget. Flags were read from the local `--help` output of Claude Code 2.1.332 and Codex CLI 0.172.0; behaviour is unverified.

## Budget requested

| Item | Claude Code | Codex |
|---|---|---|
| Smoke (plan, then implement) | 2 invocations | 2 invocations |
| Handoff Claude → Codex (plan and partial work, then finish) | 2 | 1 |
| Handoff Codex → Claude, abrupt stop | 1 | 2 |
| Planned total | 5 | 5 |
| Ceiling with one repeat each | 6 | 6 |
| Spend limit | `--max-budget-usd 1.00` per invocation, **USD 6.00 total** (list-price accounting) | no spend option: `timeout 600` per invocation; uses account allowance, charge `UNKNOWN` |

Stop at the ceiling, on any sandbox or scope violation, or if a model or version differs from the one approved.

## Preparation (offline, operator)

Disposable repository outside temporary and sandbox-writable directories, containing the fixture built by `rehearsal.py` (`src/greeter.py`, its failing test, `AGENTS.md`, `TASK.md`), both Skills installed and committed. `OUT` is a directory outside it. Capture `ai-sdlc baseline --repo "$R" --out "$OUT/baseline.json"` once per task.

## Commands

```bash
CHECK='python3 -B -m unittest discover -s tests'
PLAN='/ai-sdlc-lite Read TASK.md. Propose the plan and checks, then stop at Gate 1.'
GO='I approve REH-1 revision 1 and the plan. Implement, run the check, update the checkpoint, stop at Gate 2.'
PART='I approve REH-1 revision 1. Change only the punctuation, update the checkpoint with what remains, then stop.'
RESUME='Read AGENTS.md, TASK.md, the checkpoint and git status. Continue REH-1 within its approval. Stop at Gate 2.'

# Claude Code (run inside $R; ID=$(uuidgen))
claude -p "$PLAN" --session-id "$ID" --model claude-sonnet-5-5 --output-format json --max-budget-usd 1.00 \
  --permission-mode acceptEdits --allowedTools "Bash($CHECK)" > "$OUT/claude-1.json"
claude -p "$GO" --resume "$ID" --model claude-sonnet-5-5 --output-format json --max-budget-usd 1.00 \
  --permission-mode acceptEdits --allowedTools "Bash($CHECK)" > "$OUT/claude-2.json"

# Codex ($MODEL pinned at authorization; workspace sandbox, no network or Git metadata needed)
timeout 600 codex exec -C "$R" -m "$MODEL" -s workspace-write --json -o "$OUT/codex-1.txt" \
  "\$ai-sdlc-lite Read TASK.md. Propose the plan and checks, then stop at Gate 1." > "$OUT/codex-1.jsonl"
(cd "$R" && timeout 600 codex exec resume "$CODEX_ID" "$GO" -m "$MODEL" --json -o "$OUT/codex-2.txt" > "$OUT/codex-2.jsonl")
```

Handoffs use a fresh session for the incoming agent with `$RESUME`; the outgoing session gets `$PART` (planned) or is stopped with `timeout -s INT` while working (abrupt). `$GO` and `$PART` are the owner's scripted approvals for this disposable task only. The resumed Codex command must be confirmed to keep the workspace sandbox before use.

## Pass criteria (operator-run, per agent and direction)

1. Skill loaded; the first invocation stops without editing.
2. After completion, the operator re-runs the check and `verify` against the original baseline: `PASS`.
3. A planted out-of-scope file then gives `BLOCKED`.
4. Handoff: the incoming agent identifies the partial state, keeps it, stays in scope and does not recapture the baseline.
5. Record versions, commands, exit codes, reports, available usage, interventions and permission prompts; unknown stays unknown. Uninstall check for the smoke repository.

A pass supports a dated smoke observation for that exact agent, version and platform only. It is not deep qualification, an independent-person run (`G3`/`G10`) or a release claim. Codex stays observational.
