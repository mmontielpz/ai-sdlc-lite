# Project state (maintainer operational checkpoint)

Replace-in-place pointer file, 50 lines at most. It holds pointers only: no decision text, no qualification results, no history (history lives in Git). It is not distributed to consumer repositories. It never grants authorization: Git is authoritative for technical repository state; `TASK.md` and explicit approval evidence are authoritative for scope and gate decisions. Update it at a gate decision, an interruption or hand-off, and when a blocker or pending decision changes, inside an approved task scope. Gate states below are copies of approval evidence.

## State

- **As of:** 2026-12-02 (`kuwaken 2.0.0a1` candidate; `ST-00`–`ST-03` `CLOSED_ACCEPTED` on `main@945d3b7a` via PR #71; `ST-04` `KUWAKEN-OSS-READINESS-001` in review). M-01 closed 2026-11-27. Branch and HEAD: run `kuwaken status`; they are not copied here.
- **Strategic direction & target identity:** **KUWAKEN** (*Agentic Engineering Framework*, `CONDITIONAL_GO`, `2.0.0a1`, MIT) for experimental open-source alpha distribution and **KARASU** adoption. Mandatory P0 providers: Claude Code, Codex, Antigravity/AGY, GitHub Copilot. Policy: Remote-First Engineering + Frozen Engineering Core. TAKO, KERN, and Master Roadmap V3 beyond alpha remain on HOLD.
- **Operational milestones (`ROADMAP.md`):** `ST-00` (`CLOSED_ACCEPTED`) → `ST-01` (`CLOSED_ACCEPTED`, PR #69) → `ST-02` (`CLOSED_ACCEPTED`, PR #70) → `ST-03` (`CLOSED_ACCEPTED`, PR #71) → `ST-04` OSS Readiness (in review) → `ST-05` Experimental Alpha Distribution → `ST-06` KARASU Adoption.
- **Pinned baselines:** current development `2.0.0a1` (from `main@945d3b7a`, tree `87680180`); frozen `2.0.0.dev1` preserved at `9318309` (OD-10, OD-51); `2.0.0.dev2` (`c864bc8`) and `2.0.0.dev3` (`5816d7a8`) preserved. Canonical trunk `main`. Frozen legacy tips (`0` unique commits, `legacy-branch-freeze`): `develop` `d1cdf851`, `master` `7f925cd0`. No tag or public release is authorized.
- **Last verified base:** `945d3b7add88810aae4f41e559688f3a70272437` (PR #71, `KUWAKEN-MULTI-PROVIDER-QUALIFICATION-001`, merged on `main`, tree `87680180e9fcccc8666fb68ab49e594226388106`, CI run `46995533767`, 8/8 checks PASS).
- **Integrated since previous checkpoint:** [PR #70](https://github.com/mmontielpz/ai-sdlc-lite/pull/70) (`a3911f4`, KUWAKEN `2.0.0a1` migration & Kuwa assets) and [PR #71](https://github.com/mmontielpz/ai-sdlc-lite/pull/71) (`945d3b7`, ST-03 4-provider live qualification & adapter declarations).
- **Frozen Engineering Core:** `scripts/verify_scope.py` (`d74ecc8a...`), `/1` schemas, `registry_version: 1`, golden fixtures, stdlib-only Python `>=3.9`, immutable CI pins, and historical evidence remain frozen for alpha.
- **Brand, custody & recovery:** Kuwa assets verified (`KUWAKEN-VISUAL-REVIEW-V2.zip`); sanitized historical, ST-03, and ST-04 evidence preserved in `mmontielpz/ai-sdlc-lite-evidence`; clean-room remote recovery verified. `OD-36` offline/remote encrypted custody due 2026-12-27.
- **Engineering Lab & Qualification:** `Q1` deterministic CI PASS; `Q2` PARTIAL (ST-03 4/4 Linux providers PASS; independent human `G3`/`G10` PENDING — bootstrap in `docs/release/ST05-RELEASE-READINESS.md`); `Q3` NOT_MET (0 real pilots). `TD-PERF-001` deferred post-alpha.
- **Authorization boundary:** Internal engineering only. Public release, package publication, remote repository rename, website deployment, domain purchase, and trademark filing are not authorized.
- **Remaining release blockers:** (1) ST-04 Gate 2; (2) Independent human `G3`/`G10` qualification; (3) Owner-supplied `CODE_OF_CONDUCT.md` private contact; (4) `OD-36` encrypted backup (due 2026-12-27); (5) Owner `RG-1`–`RG-8` ratification & explicit `ST-05` release authorization.
- **Pending decisions** (register IDs only): RG-1, RG-2, RG-3, RG-4, RG-5, RG-6, RG-7, RG-8, D1, D3, D8, P-6, P-8, P-9.
- **Next action:** Complete Gate 2 for `KUWAKEN-OSS-READINESS-001` (`ST-04`), complete owner `G3`/`G10` + CoC contact, then execute `ST-05` (Experimental Alpha Distribution).

## References

- Decisions: `docs/product/OWNER_DECISION_AMENDMENTS.md`; authority map: `docs/product/README.md`.
- Roadmap: `ROADMAP.md`. Qualification status: `QUALIFICATION_MATRIX.md`.
- Workflow & contracts: `WORKFLOW.md`, `RESULT_CONTRACT.md`, `SECURITY.md`.
- Findings & metrics: `docs/engineering/FINDINGS_REGISTER.csv`, `docs/engineering/METRICS_CATALOG.csv`.
