# Project state (maintainer operational checkpoint)

Replace-in-place pointer file, 50 lines at most. It holds pointers only: no decision text, no qualification results, no history (history lives in Git). It is not distributed to consumer repositories. It never grants authorization: Git is authoritative for technical repository state; `TASK.md` and explicit approval evidence are authoritative for scope and gate decisions. Update it at a gate decision, an interruption or hand-off, and when a blocker or pending decision changes, inside an approved task scope. Gate states below are copies of approval evidence.

## State

- **As of:** 2026-12-02 (`forgi-sdlc 2.0.0.dev3`; PR #66 `FORGI-IDENTITY-MIGRATION-001` and PR #67 `FORGI-ENGINEERING-KNOWLEDGE-IMPLEMENTATION-001` `CLOSED_ACCEPTED` on `main@dc404fb9`; `FORGI-ADAPTIVE-METHODOLOGY-EVOLUTION-001` in review; Master Roadmap V3 active). M-01 closed 2026-11-27. Branch and HEAD: run `forgi status`; they are not copied here.
- **Product identity & focus:** Commercial brand **FORGI** (*The Adaptive AI-SDLC*); distribution `forgi-sdlc`; dual CLI `forgi` (primary) + `ai-sdlc` (legacy alias); internal Python namespace `ai_sdlc` preserved; canonical Skill `.agents/skills/forgi/SKILL.md`. Full focus on FORGI; KARUSU, TAKO, KERN, and Global-T remain on HOLD.
- **Master Roadmap V3:** `01. Foundation` (in progress) → `02. Product Engineering` → `03. Engineering Excellence` → `04. Product Experience` → `05. Public Release`; **Scientific Research** is transversal and non-release-blocking (`ROADMAP.md`).
- **Pinned baselines:** current development identity `2.0.0.dev3`; frozen `2.0.0.dev1` experimental baseline preserved at `9318309` (OD-10, OD-51); `2.0.0.dev2` (`c864bc8`) and pre-identity `2.0.0.dev3` (`18c4896`) preserved. Canonical trunk `main`. Frozen legacy tips (0 unique commits, pending owner-authorized retirement notice): `develop` `d1cdf851bac17d84147e7509a63cb0bbe6581cef`, `master` `7f925cd0c45b6501d743d09ebd8c9569edced40e`. No tag or public release is authorized.
- **Last verified base:** `dc404fb96519a819fe8b6ae117241140dbb579e4` (PR #67, `FORGI-ENGINEERING-KNOWLEDGE-IMPLEMENTATION-001`, merged on `main`, tree `38f989fb626112ef401fea663f1680edf0dde118`). PR #64 (`docs/plumb-brand-proposal`, `a238ddb`) superseded; not merged.
- **Integrated since previous checkpoint:** [PR #66](https://github.com/mmontielpz/ai-sdlc-lite/pull/66) (`cce7b89`, FORGI identity migration) and [PR #67](https://github.com/mmontielpz/ai-sdlc-lite/pull/67) (`dc404fb`, native `references/` Engineering Knowledge Foundation `WP-1`–`WP-3` + 3 prioritized use-case playbooks).
- **Adaptive Methodology Evolution:** `FORGI-ADAPTIVE-METHODOLOGY-EVOLUTION-001` (in review) adds adaptable capabilities, four-axis trust & `L0–L7` separation, refined MSE, `DECLARED`/`OBSERVED`/`DERIVED` provenance, closed-loop experience evolution, and 8-scenario offline validation while preserving `/1` schemas and `scripts/verify_scope.py`.
- **Engineering Lab & Qualification:** `Q1` deterministic CI PASS; `Q2` PARTIAL (independent-person `G3`/`G10` PENDING; no person-recorded smoke row); `Q3` NOT_MET (0 real pilots; prior internal runs are historical dogfooding only, not qualified experiments).
- **Freeze & custody status:** EXPERIMENTAL-BASELINE-FREEZE-001 CLOSED under OD-51. F8 remains PARTIAL under exception through 2026-12-27 (OD-36). W02 closed; W01 on hold. Private evidence held outside the repository (D12).
- **Authorization boundary:** Internal engineering only. Public release, package publication, remote repository rename, website deployment, domain purchase, and trademark filing are not authorized.
- **Remaining release blockers:** (1) Formal trademark screening (IMPI, USPTO, EUIPO, WIPO — Classes 9, 42, 41 covering `FORGI`, `Forigi`, `FORGE`); (2) OD-36 offline/remote restricted copies & owner key restore due 2026-12-27; (3) independent human clean-room qualification (`G3`/`G10`, `GF-06`) and person-recorded Claude Code smoke; (4) Code of Conduct contact, ecosystem SVG attributions, legacy branch retirement notice, and `RG-1`..`RG-8` (incl. `RG-2` versioning policy).
- **Pending decisions** (register IDs only): RG-1, RG-2, RG-3, RG-4, RG-5, RG-6, RG-8, D1, D3, D8, P-6, P-8, P-9.
- **Next action:** Complete Gate 2 for `FORGI-ADAPTIVE-METHODOLOGY-EVOLUTION-001`, then advance into Master Roadmap V3 `02. Product Engineering` and `03. Engineering Excellence` (`ROADMAP.md`).

## References

- Decisions: `docs/product/OWNER_DECISION_AMENDMENTS.md`; authority map: `docs/product/README.md`.
- Roadmap: `ROADMAP.md`. Qualification status: `QUALIFICATION_MATRIX.md`.
- Workflow & contracts: `WORKFLOW.md`, `RESULT_CONTRACT.md`, `SECURITY.md`.
- Findings & metrics: `docs/engineering/FINDINGS_REGISTER.csv`, `docs/engineering/METRICS_CATALOG.csv`.
