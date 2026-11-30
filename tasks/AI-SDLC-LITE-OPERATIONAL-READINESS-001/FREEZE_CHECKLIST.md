# Acceptance checklist for EXPERIMENTAL-BASELINE-FREEZE-001 (prepared; no freeze made)

States below are for the integrated baseline `c3a31d8f1deef6fcbfe0a6d656e2275bf49c10dc` (2026-11-30). Evidence: `tasks/AI-SDLC-LITE-FREEZE-PREPARATION-001/RESULT.md`. The earlier states are in Git history.

The internal experimental tier is "V1 Experimental" in `docs/product/RELEASE_GATES_RECONCILED.md` section 3.1: no `G1`–`G10` compliance is claimed. No tag, publication or release (OD-10).

| # | Criterion | Evidence required | State for the integrated baseline |
|---|---|---|---|
| F1 | Exact commit on `main` after this mission's Gate 2, CI and CodeQL green | SHA, run IDs | **met** for `c3a31d8`: CI `46485326646`, CodeQL `46485326863`, 0 open alerts |
| F2 | Reproducible wheel from F1 | two builds identical (Ubuntu CI step), wheel SHA-256; wheel retained in custody | **met**: two identical local builds `a08760ae…`; Ubuntu CI step identical builds `bc64db02…` (toolchains differ). Local wheel retained; offline copy pending |
| F3 | Installed manifest | `init --apply` and `--check` for each target; manifest SHA-256 | **met**: four files per target; manifest `cc2ad13d…` for both |
| F4 | Clean-project install and verification, offline, from the F2 wheel | install, check, upgrade, uninstall; example `PASS`; planted violation `BLOCKED` | **met**: including upgrade from the earlier 44-file bundle |
| F5 | Agent smoke for every agent to be used | dated observation per `LIVE_SMOKE_PLAN.md` | **observed once** for both, agent-recorded, non-interactive, synthetic; not a qualification |
| F6 | Handoff rehearsal, both directions with interruption | offline `rehearsal.py` on the F2 wheel, and the live cases | **met** with limits: offline 39 expectations met; live both directions, one run each; Claude to Codex needed a second approval |
| F7 | Capabilities and limits statement | per capability: Documented, Implemented, Tested, Observed (gates document section 3.2) | **prepared** below; needs acceptance |
| F8 | Custody | `CUSTODY_PROCEDURE.md` executed, or the owner records what remains and why | **partial, due 2026-12-27**: local encrypted package restored and compared; owner key step untested; offline and remote copies pending |
| F9 | Internal-use restrictions accepted | below | proposed, needs acceptance |
| F10 | Controlled patch policy accepted | below | proposed, needs acceptance |
| F11 | Owner accepts the exact F1 commit | decision reference | **open** |

**Capabilities (F7)**, highest step with evidence for `c3a31d8`. No capability is rated `Qualified` or `Pilot-used`.

| Capability | Step | Basis |
|---|---|---|
| `baseline`, `verify` | Observed | deterministic suite; operator use on live smoke output |
| `seal`, `delivery` (local commit and recovery) | Tested | deterministic suite only |
| Skill install, check, upgrade, uninstall | Tested | deterministic suite and offline F4 |
| Claude Code with the Skill | Observed | 2.1.332, non-interactive, one synthetic task |
| Codex with the Skill (observational) | Observed | 0.172.0, non-interactive, one synthetic task |
| Handoff between the two agents | Observed | once in each direction |
| Interactive Codex permissions and host approval | Documented | not exercised |
| Experience journal, measurement records (experimental) | Tested | deterministic suite; rehearsal and smoke capture |

**Limits to state (F7):** Linux only; verification is after execution and does not confine an agent; the verifier runs no checks; records are unauthenticated; untracked contents are not read by default; journal and measurement are experimental; Codex observational and unqualified; no benchmark, efficiency or independent-person evidence.

**Internal-use restrictions (F9):** only projects the owner authorizes by name; both human gates; no public, support or qualification claim; no confidential or third-party data in framework records; observations kept private and outside Git; each task records the frozen identity (commit and wheel SHA-256).

**Controlled patch policy (F10):** patch only a false `PASS` or missed protected or scope violation; loss or unrequested change of data; exposure of secrets or confidential data; an install or upgrade failure with no workaround; or a provider change that breaks the gates. Each patch has its own two gates, the smallest change, a regression test and a new recorded identity; observations stay separated by identity. Everything else goes to the findings register for the next version.

If F5 or F8 cannot be completed, the owner may freeze with the agent or item explicitly excluded; it is never marked done.
