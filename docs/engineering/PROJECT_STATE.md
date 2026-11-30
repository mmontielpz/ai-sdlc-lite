# Project state (maintainer operational checkpoint)

Replace-in-place pointer file, 50 lines at most. It holds pointers only: no decision text, no qualification results, no history (history lives in Git). It is not distributed to consumer repositories. It never grants authorization: Git is authoritative for technical repository state; `TASK.md` and explicit approval evidence are authoritative for scope and gate decisions. Update it at a gate decision, an interruption or hand-off, and when a blocker or pending decision changes, inside an approved task scope. Gate states below are copies of approval evidence.

## State

- **As of:** 2026-11-30 (bounded internal experimental baseline accepted under OD-51). M-01 closed 2026-11-27. Branch and HEAD: run `ai-sdlc status`; they are not copied here.
- **Pinned baselines:** product version `2.0.0.dev1` (EXPERIMENTAL, OD-10). Canonical trunk `main`. The accepted experimental identity is pinned in the [freeze checklist](../../tasks/AI-SDLC-LITE-OPERATIONAL-READINESS-001/FREEZE_CHECKLIST.md). Frozen legacy tips: `develop` `d1cdf851bac17d84147e7509a63cb0bbe6581cef`, `master` `7f925cd0c45b6501d743d09ebd8c9569edced40e`. The current tip is read from Git, not recorded here. No tag is authorized.
- **Last verified base:** `9318309c895cfc80cbfeae985b00f9346f835dc4` (PR #57, EXPERIMENTAL-BASELINE-FREEZE-001, post-merge CI and CodeQL passed). The website stays deployed from `d2f4bb66aaef894539ccefe8b75707d2f7bd9560`.
- **Integrated since the previous checkpoint:** [PR #58](https://github.com/mmontielpz/ai-sdlc-lite/pull/58) recorded the OD-51 acceptance at `e49d4fffeeaf750623d86e4a5df61a9640ab0ac8`. Post-merge CI and CodeQL passed.
- **Freeze status:** EXPERIMENTAL-BASELINE-FREEZE-001 CLOSED under OD-51. F8 remains PARTIAL under the exception through 2026-12-27. W02 stays closed. W01 is on hold, PARTIAL and unaccepted. Evidence and restricted provenance are held outside the repository (D12).
- **Gates:** Owner accepted the exact experimental baseline under OD-51. Independent-person qualification (G3/G10) remains NOT_MET. Lifecycle and closure semantics are in `WORKFLOW.md`.
- **Authorization boundary:** internal use is bounded by OD-51. KARUSU integration, further live agent runs, benchmark execution and spending (RG-6), evidence upload or key transfer, website publications, hosted or global settings changes, legacy branch changes, tags, package publication and releases are not authorized. Public visibility is not release authorization.
- **Blockers:** Open: offline and remote restricted copies and the owner key restore step due 2026-12-27 (OD-36). Codex unqualified; no person-recorded smoke row. No private conduct contact is published. Direct-push, force-push and deletion rejection are NOT_TESTED. Public-release blockers stay in force: `ROADMAP.md`. WSL2-001 remains suspended and deferred (OD-31).
- **Pending decisions** (register IDs only): RG-1, RG-2 (permanent versioning and tagging policy; OD-10 preserves `2.0.0.dev1` and authorizes no tag or release), RG-3, RG-4, RG-5, RG-6, RG-8, D1, D3, D8, P-6, P-8, P-9.
- **Next action:** Owner custody follow-up by the OD-36 deadline. Open engineering items are in `FINDINGS_REGISTER.csv` and website backlog is in `website/README.md`.

## References

- Decisions: `docs/product/OWNER_DECISION_AMENDMENTS.md` (Decision register); authority map: `docs/product/README.md`.
- Roadmap (current sequence at the top): `ROADMAP.md`. Qualification status and claims: `QUALIFICATION_MATRIX.md`.
- Workflow, context and checkpoint rules: `WORKFLOW.md` (Authority, context and checkpoint).
- Findings and metrics: `docs/engineering/FINDINGS_REGISTER.csv`, `docs/engineering/METRICS_CATALOG.csv`; pilot measurement: `docs/research/BENCHMARK_PROTOCOL.md` section 5.
