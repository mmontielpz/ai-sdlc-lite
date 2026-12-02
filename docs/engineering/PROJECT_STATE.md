# Project state (maintainer operational checkpoint)

Replace-in-place pointer file, 50 lines at most. It holds pointers only: no decision text, no qualification results, no history (history lives in Git). It is not distributed to consumer repositories. It never grants authorization: Git is authoritative for technical repository state; `TASK.md` and explicit approval evidence are authoritative for scope and gate decisions. Update it at a gate decision, an interruption or hand-off, and when a blocker or pending decision changes, inside an approved task scope. Gate states below are copies of approval evidence.

## State

- **As of:** 2026-12-02 (`forgi-sdlc 2.0.0.dev3`; PR #66 `FORGI-IDENTITY-MIGRATION-001` `CLOSED_ACCEPTED` on `main@cce7b89a`; `FORGI-ENGINEERING-KNOWLEDGE-FOUNDATION-001` research complete; `FORGI-ENGINEERING-KNOWLEDGE-IMPLEMENTATION-001` WP-1/WP-2/WP-3 in review). M-01 closed 2026-11-27. Branch and HEAD: run `forgi status`; they are not copied here.
- **Product identity & focus:** Commercial brand **FORGI** (*The Adaptive AI-SDLC*); distribution `forgi-sdlc`; dual CLI `forgi` (primary) + `ai-sdlc` (legacy alias); internal Python namespace `ai_sdlc` preserved; canonical Skill `.agents/skills/forgi/SKILL.md`. Full focus on FORGI; KARUSU, TAKO, KERN, and Global-T remain on HOLD.
- **Pinned baselines:** current development identity `2.0.0.dev3`; frozen `2.0.0.dev1` experimental baseline preserved at `9318309` (OD-10, OD-51); `2.0.0.dev2` (`c864bc8`) and pre-identity `2.0.0.dev3` (`18c4896`) preserved. Canonical trunk `main`. Frozen legacy tips (0 unique commits, pending owner-authorized retirement notice): `develop` `d1cdf851bac17d84147e7509a63cb0bbe6581cef`, `master` `7f925cd0c45b6501d743d09ebd8c9569edced40e`. No tag or public release is authorized.
- **Last verified base:** `cce7b89a5f6b0241d8c346f584471384fbf15bf2` (PR #66, `FORGI-IDENTITY-MIGRATION-001`, merged on `main`, tree `8471925b7ea5c471bfc9c34f756c22bb190e292a`). PR #64 (`docs/plumb-brand-proposal`, `a238ddb`) superseded; not merged.
- **Integrated since previous checkpoint:** [PR #65](https://github.com/mmontielpz/ai-sdlc-lite/pull/65) (`18c4896`, canonical 48×48 pixel-art mascot & website `GF-25` fix) and [PR #66](https://github.com/mmontielpz/ai-sdlc-lite/pull/66) (`cce7b89`, FORGI identity migration: `forgi-sdlc`, dual CLI, canonical `forgi` Skill + fail-closed legacy migration, FORGI wordmarks/social card).
- **Engineering Knowledge & Use Case Library:** Native `references/` progressive-disclosure foundation (3 core practice modules + 3 prioritized use-case playbooks: `repository-audit`, `repository-migration`, `website-engineering`) implemented under `FORGI-ENGINEERING-KNOWLEDGE-IMPLEMENTATION-001` (pending Gate 2). Remaining 11 use cases deferred until real pilot demand.
- **Engineering Lab & Qualification:** `Q1` deterministic CI PASS; `Q2` PARTIAL (independent-person `G3`/`G10` PENDING; no person-recorded smoke row); `Q3` NOT_MET (0 real pilots; prior internal runs are historical dogfooding only, not qualified experiments).
- **Freeze & custody status:** EXPERIMENTAL-BASELINE-FREEZE-001 CLOSED under OD-51. F8 remains PARTIAL under exception through 2026-12-27 (OD-36). W02 closed; W01 on hold. Private evidence held outside the repository (D12).
- **Authorization boundary:** Internal engineering only. Public release, package publication, remote repository rename, website deployment, domain purchase, and trademark filing are not authorized.
- **Remaining release blockers:** (1) Formal trademark screening (IMPI, USPTO, EUIPO, WIPO — Classes 9, 42, 41 covering `FORGI`, `Forigi`, `FORGE`); (2) OD-36 offline/remote restricted copies & owner key restore due 2026-12-27; (3) independent human clean-room qualification (`G3`/`G10`, `GF-06`) and person-recorded Claude Code smoke; (4) Code of Conduct contact, ecosystem SVG attributions, legacy branch retirement notice, and `RG-1`..`RG-8` (incl. `RG-2` versioning policy).
- **Pending decisions** (register IDs only): RG-1, RG-2, RG-3, RG-4, RG-5, RG-6, RG-8, D1, D3, D8, P-6, P-8, P-9.
- **Next action:** Complete Gate 2 for `FORGI-ENGINEERING-KNOWLEDGE-IMPLEMENTATION-001`, then proceed to Engineering Lab & Qualification / release-blocker closure (`ROADMAP.md`).

## References

- Decisions: `docs/product/OWNER_DECISION_AMENDMENTS.md`; authority map: `docs/product/README.md`.
- Roadmap: `ROADMAP.md`. Qualification status: `QUALIFICATION_MATRIX.md`.
- Workflow & contracts: `WORKFLOW.md`, `RESULT_CONTRACT.md`, `SECURITY.md`.
- Findings & metrics: `docs/engineering/FINDINGS_REGISTER.csv`, `docs/engineering/METRICS_CATALOG.csv`.
