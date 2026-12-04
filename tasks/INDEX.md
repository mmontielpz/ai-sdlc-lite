# Historical Task Archive Index (`tasks/`)

Navigation index for the 26 historical task directories under `tasks/`. All historical directories, paths, and file bytes are preserved unchanged; this index adds in-place classification and pointers only and grants no authorization or qualification.

**Active canonical records:**
- Roadmap & sequence: [ROADMAP.md](../ROADMAP.md) · [docs/PUBLIC_ROADMAP.md](../docs/PUBLIC_ROADMAP.md)
- Project state & findings: [docs/engineering/PROJECT_STATE.md](../docs/engineering/PROJECT_STATE.md) · [docs/engineering/FINDINGS_REGISTER.csv](../docs/engineering/FINDINGS_REGISTER.csv)
- Qualification status: [QUALIFICATION_MATRIX.md](../QUALIFICATION_MATRIX.md) · [QUALIFICATION.md](../QUALIFICATION.md)
- Research & protocols: [docs/research/RESEARCH_AGENDA.md](../docs/research/RESEARCH_AGENDA.md) · [docs/research/BENCHMARK_PROTOCOL.md](../docs/research/BENCHMARK_PROTOCOL.md) (protocol-only; `0` benchmark runs)

## Evidence Kind Labels

- **protocol-only:** Design, specification, or frozen checklist without execution runs.
- **hosted CI:** Deterministic automated suite or workflow evidence recorded on a dated commit.
- **dogfooding:** Bounded internal execution or rehearsal records; not independent qualification.
- **independent qualification:** Observer-recorded clean-room evidence scoped to a named candidate and platform (tracked in `QUALIFICATION_MATRIX.md`).
- **benchmark:** Comparative experimental runs under `BENCHMARK_PROTOCOL.md` (none executed to date).

## Historical Task Directories (Bytes Unchanged)

| Directory | Primary Artifacts | Evidence Kind | Disposition / Pointer |
| --- | --- | --- | --- |
| `AI-SDLC-LITE-011C` | [RESULT.md](AI-SDLC-LITE-011C/RESULT.md) | dogfooding | Archived historical slice (`2026-11` Codex/early workflow) |
| `AI-SDLC-LITE-019B` | [RESULT.md](AI-SDLC-LITE-019B/RESULT.md) | dogfooding | Archived historical slice |
| `AI-SDLC-LITE-019D` | [RESULT.md](AI-SDLC-LITE-019D/RESULT.md) | dogfooding | Archived historical slice |
| `AI-SDLC-LITE-020A` | [RESULT.md](AI-SDLC-LITE-020A/RESULT.md) | dogfooding | Archived historical slice |
| `AI-SDLC-LITE-020B` | [RESULT.md](AI-SDLC-LITE-020B/RESULT.md) | dogfooding | Archived historical slice |
| `AI-SDLC-LITE-020C-MICRO-CYCLES` | [RESULT.md](AI-SDLC-LITE-020C-MICRO-CYCLES/RESULT.md) | dogfooding | Archived historical slice |
| `AI-SDLC-LITE-021B` | [RESULT.md](AI-SDLC-LITE-021B/RESULT.md) | dogfooding | Archived historical slice |
| `AI-SDLC-LITE-BENCHMARK-DESIGN-001` | [RESULT.md](AI-SDLC-LITE-BENCHMARK-DESIGN-001/RESULT.md) | protocol-only | Benchmark design only (`0` benchmark runs; see `docs/research/BENCHMARK_PROTOCOL.md`) |
| `AI-SDLC-LITE-CONF-REMEDIATION-001` | [RESULT.md](AI-SDLC-LITE-CONF-REMEDIATION-001/RESULT.md) | hosted CI / dogfooding | Archived historical remediation |
| `AI-SDLC-LITE-ENGINEERING-FOUNDATION-002` | [RESULT.md](AI-SDLC-LITE-ENGINEERING-FOUNDATION-002/RESULT.md) | hosted CI / dogfooding | Archived foundation baseline record |
| `AI-SDLC-LITE-FREEZE-PREPARATION-001` | [RESULT.md](AI-SDLC-LITE-FREEZE-PREPARATION-001/RESULT.md) | dogfooding | Agent-recorded `2026-11-30` smoke/handoff observation (`c3a31d8`; not independent qualification) |
| `AI-SDLC-LITE-M01-CLOSE-AND-PILOT-READY` | [RESULT.md](AI-SDLC-LITE-M01-CLOSE-AND-PILOT-READY/RESULT.md) | hosted CI / dogfooding | Archived `M-01` trunk/custody closure record |
| `AI-SDLC-LITE-M064A` | [TASK.md](AI-SDLC-LITE-M064A/TASK.md) | protocol-only | Historical `W01` task scope (`W01` on hold per OD-38) |
| `AI-SDLC-LITE-OPERATIONAL-READINESS-001` | [RESULT.md](AI-SDLC-LITE-OPERATIONAL-READINESS-001/RESULT.md), [FREEZE_CHECKLIST.md](AI-SDLC-LITE-OPERATIONAL-READINESS-001/FREEZE_CHECKLIST.md), [CUSTODY_PROCEDURE.md](AI-SDLC-LITE-OPERATIONAL-READINESS-001/CUSTODY_PROCEDURE.md), [LIVE_SMOKE_PLAN.md](AI-SDLC-LITE-OPERATIONAL-READINESS-001/LIVE_SMOKE_PLAN.md), [rehearsal.py](AI-SDLC-LITE-OPERATIONAL-READINESS-001/rehearsal.py) | protocol-only / dogfooding | OD-51 `2.0.0.dev1` (`9318309`) freeze checklist, rehearsal, and historical `GF-23`/`GF-24` observations |
| `AI-SDLC-LITE-REPOSITORY-GOVERNANCE-001-S9A` | [RESULT.md](AI-SDLC-LITE-REPOSITORY-GOVERNANCE-001-S9A/RESULT.md) | hosted CI / dogfooding | Archived governance alignment record |
| `AI-SDLC-LITE-SAFETY-D2B-001` | [RESULT.md](AI-SDLC-LITE-SAFETY-D2B-001/RESULT.md) | hosted CI / dogfooding | Archived safety slice |
| `AI-SDLC-LITE-SAFETY-D4-002` | [RESULT.md](AI-SDLC-LITE-SAFETY-D4-002/RESULT.md) | hosted CI / dogfooding | Archived safety slice |
| `AI-SDLC-LITE-SAFETY-S1-001` | [RESULT.md](AI-SDLC-LITE-SAFETY-S1-001/RESULT.md) | hosted CI / dogfooding | Archived safety slice |
| `AI-SDLC-LITE-SAFETY-S2-001` | [RESULT.md](AI-SDLC-LITE-SAFETY-S2-001/RESULT.md) | hosted CI / dogfooding | Archived safety slice |
| `AI-SDLC-LITE-SAFETY-S3-001` | [RESULT.md](AI-SDLC-LITE-SAFETY-S3-001/RESULT.md) | hosted CI / dogfooding | Archived safety slice |
| `AI-SDLC-LITE-UX-002` | [RESULT.md](AI-SDLC-LITE-UX-002/RESULT.md) | hosted CI / dogfooding | Archived UX slice |
| `AI-SDLC-LITE-V2-04B` | [RESULT.md](AI-SDLC-LITE-V2-04B/RESULT.md) | hosted CI / dogfooding | Archived `v2` development slice |
| `AI-SDLC-LITE-V2-04E` | [RESULT.md](AI-SDLC-LITE-V2-04E/RESULT.md) | hosted CI / dogfooding | Archived `v2` development slice |
| `AI-SDLC-LITE-V2-04F` | [RESULT.md](AI-SDLC-LITE-V2-04F/RESULT.md) | hosted CI / dogfooding | Archived `v2` development slice |
| `AI-SDLC-LITE-V2-04G` | [RESULT.md](AI-SDLC-LITE-V2-04G/RESULT.md) | hosted CI / dogfooding | Archived `v2` development slice |
| `AI-SDLC-LITE-V2-04G-02` | [RESULT.md](AI-SDLC-LITE-V2-04G-02/RESULT.md) | hosted CI / dogfooding | Archived `v2` development slice |
