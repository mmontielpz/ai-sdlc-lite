# Acceptance checklist for EXPERIMENTAL-BASELINE-FREEZE-001 (prepared; no freeze made)

The internal experimental tier is "V1 Experimental" in `docs/product/RELEASE_GATES_RECONCILED.md` section 3.1: no `G1`–`G10` compliance is claimed. No tag, publication or release (OD-10).

| # | Criterion | Evidence required | State on 2026-11-30 |
|---|---|---|---|
| F1 | Exact commit on `main` after this mission's Gate 2, CI and CodeQL green | SHA, run IDs | open |
| F2 | Reproducible wheel from F1 | two builds identical (Ubuntu CI step), wheel SHA-256; wheel retained in custody | open; CI builds twice per run |
| F3 | Installed manifest | `init --apply` and `--check` for each target; manifest SHA-256 | open |
| F4 | Clean-project install and verification, offline, from the F2 wheel | install, check, upgrade, uninstall; example `PASS`; planted violation `BLOCKED` | open; `PASS` and `BLOCKED` rehearsed on a pre-mission wheel |
| F5 | Agent smoke for every agent to be used | dated observation per `LIVE_SMOKE_PLAN.md` | **not run** |
| F6 | Handoff rehearsal, both directions with interruption | offline `rehearsal.py` on the F2 wheel, and the live cases | offline simulated only |
| F7 | Capabilities and limits statement | per capability: Documented, Implemented, Tested, Observed (gates document section 3.2) | open |
| F8 | Custody | `CUSTODY_PROCEDURE.md` executed, or the owner records what remains and why | **open, due 2026-12-27** |
| F9 | Internal-use restrictions accepted | below | proposed |
| F10 | Controlled patch policy accepted | below | proposed |
| F11 | Owner accepts the exact F1 commit | decision reference | open |

**Limits to state (F7):** Linux only; verification is after execution and does not confine an agent; the verifier runs no checks; records are unauthenticated; untracked contents are not read by default; journal and measurement are experimental; Codex observational and unqualified; no benchmark, efficiency or independent-person evidence.

**Internal-use restrictions (F9):** only projects the owner authorizes by name; both human gates; no public, support or qualification claim; no confidential or third-party data in framework records; observations kept private and outside Git; each task records the frozen identity (commit and wheel SHA-256).

**Controlled patch policy (F10):** patch only a false `PASS` or missed protected or scope violation; loss or unrequested change of data; exposure of secrets or confidential data; an install or upgrade failure with no workaround; or a provider change that breaks the gates. Each patch has its own two gates, the smallest change, a regression test and a new recorded identity; observations stay separated by identity. Everything else goes to the findings register for the next version.

If F5 or F8 cannot be completed, the owner may freeze with the agent or item explicitly excluded; it is never marked done.
