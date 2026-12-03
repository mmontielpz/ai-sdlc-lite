# Project state (maintainer operational checkpoint)

Replace-in-place pointer file, 50 lines at most. It holds pointers only: no decision text, no qualification results, no history (history lives in Git). It is not distributed to consumer repositories. It never grants authorization: Git is authoritative for technical repository state; `TASK.md` and explicit approval evidence are authoritative for scope and gate decisions. Update it at a gate decision, an interruption or hand-off, and when a blocker or pending decision changes, inside an approved task scope. Gate states below are copies of approval evidence.

## State

- **As of:** 2026-12-02 (`kuwaken 2.0.0a1` candidate; `ST-00`, `ST-01`, `ST-02` `CLOSED_ACCEPTED` on `main@a3911f47` via PR #70; `ST-03` `KUWAKEN-MULTI-PROVIDER-QUALIFICATION-001` 4/4 PASS in review). M-01 closed 2026-11-27. Branch and HEAD: run `kuwaken status`; they are not copied here.
- **Strategic direction & target identity:** **KUWAKEN** (*Agentic Engineering Framework*, `CONDITIONAL_GO`, `2.0.0a1`, MIT) for experimental open-source alpha distribution and **KARASU** adoption. Mandatory P0 providers: Claude Code, Codex, Antigravity/AGY, GitHub Copilot. Policy: Remote-First Engineering + Frozen Engineering Core. TAKO, KERN, and Master Roadmap V3 beyond alpha remain on HOLD.
- **Operational milestones (`ROADMAP.md`):** `ST-00` (`CLOSED_ACCEPTED`) → `ST-01` (`CLOSED_ACCEPTED`, PR #69) → `ST-02` (`CLOSED_ACCEPTED`, PR #70) → `ST-03` Native 4-Provider Qualification (4/4 PASS, in review) → `ST-04` Repo Consolidation & OSS Readiness → `ST-05` Experimental Alpha Distribution → `ST-06` KARASU Adoption.
- **Pinned baselines:** current development `2.0.0a1` (from `main@a3911f47`, tree `5f0331ed`); frozen `2.0.0.dev1` preserved at `9318309` (OD-10, OD-51); `2.0.0.dev2` (`c864bc8`) and `2.0.0.dev3` (`5816d7a8`) preserved. Canonical trunk `main`. Frozen legacy tips (`0` unique commits, pending ST-04 retirement notice): `develop` `d1cdf851`, `master` `7f925cd0`. No tag or public release is authorized.
- **Last verified base:** `a3911f473a4ca779b6ade77412cea89a1601ac95` (PR #70, `KUWAKEN-MIGRATION-AND-CONSOLIDATION-001` + visual recovery, merged on `main`, tree `5f0331ed27ad324444d06fe696b7db7a74f8ee71`, CI run `46987137357`, 8/8 checks PASS).
- **Integrated since previous checkpoint:** [PR #69](https://github.com/mmontielpz/ai-sdlc-lite/pull/69) (`96350de`, `ST-00`–`ST-06` roadmap sync) and [PR #70](https://github.com/mmontielpz/ai-sdlc-lite/pull/70) (`a3911f4`, KUWAKEN `2.0.0a1` identity, Kuwa assets, AGY adapter, `OPT-01/02/04/06`).
- **Frozen Engineering Core:** `scripts/verify_scope.py` (`d74ecc8a...`), `/1` schemas, `registry_version: 1`, golden fixtures, stdlib-only Python `>=3.9`, immutable CI pins, and historical evidence remain frozen for alpha.
- **Brand & remote custody:** Original Kuwa beetle assets verified (`KUWAKEN-VISUAL-REVIEW-V2.zip` reconciled in `mmontielpz/ai-sdlc-lite-evidence@37a1f10`); ST-03 sanitized qualification evidence preserved in private custody. `OD-36` offline/remote encrypted custody due 2026-12-27.
- **Engineering Lab & Qualification:** `Q1` deterministic CI PASS; `Q2` PARTIAL (ST-03 4/4 native Linux providers observed PASS in `docs/qualification/ST03-MULTI-PROVIDER-QUALIFICATION.md`; independent human `G3`/`G10` PENDING); `Q3` NOT_MET (0 real pilots).
- **Authorization boundary:** Internal engineering only. Public release, package publication, remote repository rename, website deployment, domain purchase, and trademark filing are not authorized.
- **Remaining release blockers:** (1) ST-03 Gate 2 & independent human `G3`/`G10` qualification; (2) ST-04 OSS gaps (`CODE_OF_CONDUCT.md` owner-supplied private contact, attributions, legacy branch retirement, clean-room recovery, `OD-36` due 2026-12-27); (3) `RG-1`..`RG-8` & explicit ST-05 owner release authorization.
- **Pending decisions** (register IDs only): RG-1, RG-2, RG-3, RG-4, RG-5, RG-6, RG-8, D1, D3, D8, P-6, P-8, P-9.
- **Next action:** Complete Gate 2 for `KUWAKEN-MULTI-PROVIDER-QUALIFICATION-001` (`ST-03`), then execute `ST-04` (Repository Consolidation & OSS Readiness).

## References

- Decisions: `docs/product/OWNER_DECISION_AMENDMENTS.md`; authority map: `docs/product/README.md`.
- Roadmap: `ROADMAP.md`. Qualification status: `QUALIFICATION_MATRIX.md`.
- Workflow & contracts: `WORKFLOW.md`, `RESULT_CONTRACT.md`, `SECURITY.md`.
- Findings & metrics: `docs/engineering/FINDINGS_REGISTER.csv`, `docs/engineering/METRICS_CATALOG.csv`.
