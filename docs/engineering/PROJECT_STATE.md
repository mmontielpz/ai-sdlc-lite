# Project state (maintainer operational checkpoint)

Replace-in-place pointer file, 50 lines at most. It holds pointers only: no decision text, no qualification results, no history (history lives in Git). It is not distributed to consumer repositories. It never grants authorization: Git is authoritative for technical repository state; `TASK.md` and explicit approval evidence are authoritative for scope and gate decisions. Update it at a gate decision, an interruption or hand-off, and when a blocker or pending decision changes, inside an approved task scope. Gate states below are copies of approval evidence.

## State

- **As of:** 2026-12-02 (`kuwaken 2.0.0a1`; `ST-00`–`ST-04` & human `G3`/`G10` `CLOSED_ACCEPTED` on `main@1ae86c8d` via PR #72; `ST-05A` `KUWAKEN-ST05A-PUBLIC-PRESENCE-001` active). M-01 closed 2026-11-27. Branch and HEAD: run `kuwaken status`; they are not copied here.
- **Strategic direction & target identity:** **KUWAKEN** (*Agentic Engineering Framework*, `CONDITIONAL_GO`, `2.0.0a1`, MIT) for experimental open-source alpha distribution and **KARASU** adoption. Mandatory P0 providers: Claude Code, Codex, Antigravity/AGY, GitHub Copilot. Policy: Remote-First Engineering + Frozen Engineering Core. TAKO, KERN, and Master Roadmap V3 beyond alpha remain on HOLD.
- **Operational milestones (`ROADMAP.md`):** `ST-00`–`ST-04` (`CLOSED_ACCEPTED`, PR #69–#72) → `ST-05A` Public Presence (active: `mmontielpz/kuwaken` + Pages) → `ST-05B` Package Distribution (deferred: PyPI, GitHub release/tag) → `ST-06` KARASU Adoption.
- **Pinned baselines:** current development `2.0.0a1` (from `main@1ae86c8d`, tree `29c28bde`); frozen `2.0.0.dev1` preserved at `9318309` (OD-10, OD-51); `2.0.0.dev2` (`c864bc8`) and `2.0.0.dev3` (`5816d7a8`) preserved. Canonical trunk `main`. Frozen legacy tips (`0` unique commits, `legacy-branch-freeze`): `develop` `d1cdf851`, `master` `7f925cd0`. No PyPI package or GitHub release tag is published.
- **Last verified base:** `1ae86c8d3398a221dea352f9ae90ffef04af2684` (PR #72, `KUWAKEN-OSS-READINESS-001`, merged on `main`, tree `29c28bde111878e1ee956f99446853f263ab50ce`, CI run `47021599887`, 8/8 checks PASS).
- **Integrated since previous checkpoint:** [PR #71](https://github.com/mmontielpz/kuwaken/pull/71) (`945d3b7`, ST-03 4-provider live qualification) and [PR #72](https://github.com/mmontielpz/kuwaken/pull/72) (`1ae86c8`, ST-04 OSS readiness & `/kuwaken` base-path fixes).
- **Frozen Engineering Core:** `scripts/verify_scope.py` (`d74ecc8a...`), `/1` schemas, `registry_version: 1`, golden fixtures, stdlib-only Python `>=3.9`, immutable CI pins, and historical evidence remain frozen for alpha.
- **Brand, custody & recovery:** Kuwa assets & original `KUWAKEN-deploy.zip` preserved in `mmontielpz/ai-sdlc-lite-evidence@99c856a`; human `G3`/`G10` sign-off preserved at `@0cb52e2f`; clean-room recovery verified. `OD-36` offline/remote encrypted custody due 2026-12-27.
- **Engineering Lab & Qualification:** `Q1` deterministic CI PASS; `Q2` Linux `x86_64` alpha PASS (ST-03 4/4 providers PASS + independent human `G3`/`G10` `CLOSED_ACCEPTED`, `RG-4 PASS`); `Q3` NOT_MET (0 real pilots). `TD-PERF-001` deferred post-alpha.
- **Authorization boundary:** `ST-05A` Public Presence (`mmontielpz/kuwaken` rename + GitHub Pages deploy) authorized subject to Gate 2. `ST-05B` (PyPI upload, GitHub pre-release/tag, branch deletions, domain purchase, trademark filing) remains deferred/unauthorized.
- **Remaining ST-05B blockers:** (1) Owner-supplied `CODE_OF_CONDUCT.md` private contact (`RG-7`); (2) `RG-2` experimental versioning & forward-fix policy ratification; (3) `OD-36` encrypted backup disposition (due 2026-12-27); (4) Archived `docs/plumb-brand-proposal` branch retirement decision; (5) Explicit `ST-05B` publication authorization.
- **Pending decisions** (register IDs only): RG-2, RG-7, RG-8, D1, D3, D8, P-6, P-8, P-9.
- **Next action:** Complete Gate 2 for `KUWAKEN-ST05A-PUBLIC-PRESENCE-001`, rename to `mmontielpz/kuwaken`, deploy Pages to `https://mmontielpz.github.io/kuwaken/`, then plan `ST-05B` / `ST-06`.

## References

- Decisions: `docs/product/OWNER_DECISION_AMENDMENTS.md`; authority map: `docs/product/README.md`.
- Roadmap: `ROADMAP.md`. Qualification status: `QUALIFICATION_MATRIX.md`.
- Workflow & contracts: `WORKFLOW.md`, `RESULT_CONTRACT.md`, `SECURITY.md`.
- Findings & metrics: `docs/engineering/FINDINGS_REGISTER.csv`, `docs/engineering/METRICS_CATALOG.csv`.
