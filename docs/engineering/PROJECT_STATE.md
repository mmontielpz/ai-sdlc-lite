# Project state (maintainer operational checkpoint)

Replace-in-place pointer file, 50 lines at most. It holds pointers only: no decision text, no qualification results, no history (history lives in Git). It is not distributed to consumer repositories. It never grants authorization: Git is authoritative for technical repository state; `TASK.md` and explicit approval evidence are authoritative for scope and gate decisions. Update it at a gate decision, an interruption or hand-off, and when a blocker or pending decision changes, inside an approved task scope. Gate states below are copies of approval evidence.

## State

- **As of:** 2026-12-02 (`forgi-sdlc 2.0.0.dev3`; `ST-00` Foundation `CLOSED_ACCEPTED` on `main@5816d7a8` via PR #68 & Delivery Excellence `PASS`; `ST-01` `KUWAKEN-LAUNCH-READINESS-001` in review). M-01 closed 2026-11-27. Branch and HEAD: run `forgi status`; they are not copied here.
- **Strategic direction & target identity:** Transitioning FORGI into **KUWAKEN** (*Agentic Engineering Framework*, `CONDITIONAL_GO`, proposed alpha `2.0.0a1`, MIT) for experimental open-source distribution and **KARASU** adoption. Mandatory initial P0 providers: Claude Code, Codex, Antigravity/AGY, GitHub Copilot. Policy: Remote-First Engineering + Frozen Engineering Core. TAKO, KERN, and Master Roadmap V3 beyond alpha remain on HOLD.
- **Operational milestones (`ROADMAP.md`):** `ST-00` Foundation & Delivery Audit (`CLOSED_ACCEPTED`/`PASS`) → `ST-01` Launch Readiness (in review) → `ST-02` KUWAKEN Migration & Consolidation → `ST-03` Native 4-Provider Qualification → `ST-04` Repo Consolidation & OSS Readiness → `ST-05` Experimental Alpha Distribution → `ST-06` KARASU Adoption.
- **Pinned baselines:** current development `2.0.0.dev3` (`main@5816d7a8`, tree `c950338d`); frozen `2.0.0.dev1` preserved at `9318309` (OD-10, OD-51); `2.0.0.dev2` (`c864bc8`) preserved. Canonical trunk `main`. Frozen legacy tips (`0` unique commits, pending ST-04 retirement notice): `develop` `d1cdf851`, `master` `7f925cd0`. No tag or public release is authorized.
- **Last verified base:** `5816d7a8cd6dd79e7824ede2fb67c8143bfcc56c` (PR #68, `FORGI-ADAPTIVE-METHODOLOGY-EVOLUTION-001` + `FORGI-CI-RELIABILITY-RECOVERY-001`, merged on `main`, tree `c950338d3ac9bd8e180120173e042c29ae31ad9a`, CI run `46970158188` `3m46s`, CodeQL `46970146818`).
- **Integrated since previous checkpoint:** [PR #66](https://github.com/mmontielpz/ai-sdlc-lite/pull/66) (`cce7b89`), [PR #67](https://github.com/mmontielpz/ai-sdlc-lite/pull/67) (`dc404fb`), and [PR #68](https://github.com/mmontielpz/ai-sdlc-lite/pull/68) (`5816d7a`, adaptive methodology, Master Roadmap V3, pinned Playwright `1.65.1-noble` CI container).
- **Frozen Engineering Core:** `scripts/verify_scope.py`, `/1` schemas, `registry_version: 1`, golden fixtures, stdlib-only Python `>=3.9`, immutable CI pins, and historical evidence remain frozen for alpha (unfreeze only for security, critical defects, or compatibility blockers).
- **Brand & remote custody:** KUWAKEN handoff archive verified outside repo (`~/brand-assets/kuwaken/KUWAKEN-deploy.zip`, SHA-256 `3e383470...752a4b`; production SVGs/sprites pending ST-02). Private evidence repo `mmontielpz/ai-sdlc-lite-evidence` verified `PRIVATE`/`ADMIN`. `OD-36` offline/remote encrypted custody due 2026-12-27.
- **Engineering Lab & Qualification:** `Q1` deterministic CI PASS; `Q2` PARTIAL (`G3`/`G10` PENDING); `Q3` NOT_MET (0 real pilots). Live 4-provider qualification planned for `ST-03`.
- **Authorization boundary:** Internal engineering only. Public release, package publication, remote repository rename, website deployment, domain purchase, and trademark filing are not authorized.
- **Remaining release blockers:** (1) ST-02 KUWAKEN migration, production assets & `OPT-01` `pages.yml` container pin; (2) ST-03 native 4-provider live qualification & independent human `G3`/`G10`; (3) ST-04 OSS gaps (`CODE_OF_CONDUCT.md` private contact, `CITATION.cff`, attributions, legacy branch retirement, clean-room recovery, `OD-36` due 2026-12-27); (4) `RG-1`..`RG-8` & explicit ST-05 owner release authorization.
- **Pending decisions** (register IDs only): RG-1, RG-2, RG-3, RG-4, RG-5, RG-6, RG-8, D1, D3, D8, P-6, P-8, P-9.
- **Next action:** Complete Gate 2 for `KUWAKEN-LAUNCH-READINESS-001` (`ST-01`), then seek Gate 1 authorization for `ST-02` (`KUWAKEN-MIGRATION-AND-CONSOLIDATION-001`).

## References

- Decisions: `docs/product/OWNER_DECISION_AMENDMENTS.md`; authority map: `docs/product/README.md`.
- Roadmap: `ROADMAP.md`. Qualification status: `QUALIFICATION_MATRIX.md`.
- Workflow & contracts: `WORKFLOW.md`, `RESULT_CONTRACT.md`, `SECURITY.md`.
- Findings & metrics: `docs/engineering/FINDINGS_REGISTER.csv`, `docs/engineering/METRICS_CATALOG.csv`.
