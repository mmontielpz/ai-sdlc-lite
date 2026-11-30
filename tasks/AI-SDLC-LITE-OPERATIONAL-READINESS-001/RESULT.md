# Result: OPERATIONAL-READINESS-001

- **Authority:** owner mission OPERATIONAL-READINESS-001, 2026-11-30 (OD-49), the Gate 1 approval. Gate 2: PENDING.
- **Base:** `fd967f4f0d3af26053c92191871e044d15a8248a`. Baseline record captured by the agent before any edit and kept outside the repository; baseline suite reused from the hosted post-merge run on that commit. Local environment: Linux, Python 3.14, Codex CLI 0.172.0, Claude Code 2.1.332.

| Item | Result | Where |
|---|---|---|
| Record reconciliation | OD-47 integrated; OD-48, OD-49; project state, roadmap, evidence index, findings | register, `ROADMAP.md` |
| Operational workflow | written; Codex permission behaviour observed offline | `WORKFLOW.md` |
| Rehearsal | offline, **agents simulated by scripts**: both directions, announced and abrupt interruption; all expectations met on the second attempt | `rehearsal.py` |
| Experience capture | procedure and template, no code | `docs/EXPERIENCE_CONTRACT.md`, `templates/observations.csv` |
| Custody | local digests checked; procedure proposed | `CUSTODY_PROCEDURE.md` |
| Live smoke and handoff | **not run**; commands and budget proposed | `LIVE_SMOKE_PLAN.md` |
| Freeze | checklist prepared; not frozen | `FREEZE_CHECKLIST.md` |

Reproduce the rehearsal from a built and installed wheel: `python3 -I -B rehearsal.py <path-to-ai-sdlc> <new-directory>`; exit 0 means no unexpected result.

**Retained failed attempts:** the first rehearsal run had 9 unexpected results from wrong expectations in the script (simulated declarations cap at `PARTIAL`; an untracked Skill gives `BLOCKED`; the journal refuses an unlisted agent name). A first network probe ran without the proxy feature and did not enforce the domain list.

**Not established:** any live agent behaviour, interactive Codex permission behaviour, delivery from inside a Codex session, restore of any evidence copy, remote custody. Final checks on the committed head are in the pull request.
