# Result: BENCHMARK-DESIGN-001, experimental design

- **Authority:** owner mission BENCHMARK-DESIGN-001, 2026-11-30 (OD-47), the Gate 1 approval for documentation and design. Gate 2: PENDING.
- **Base:** `49cf1f8ac4ed4dfe8d0a3f1abbd883122574da33`. Baseline record captured by the agent before any edit and kept outside the repository. Local environment: Linux, Python 3.14.
- **Baseline suite:** 884 run, 2 skipped, exit 0. A first attempt stopped on the CI precondition (a second agent CLI on `PATH`) and is retained.

| Criterion | Where |
|---|---|
| Existing research reused; identifiers preserved | `docs/research/BENCHMARK_PROTOCOL.md` sections 1–5 extended, `M1`–`M5` unchanged, `HY-01`–`HY-10` unchanged |
| Research question mapping | section 6; provider continuity has no hypothesis and none was added |
| Arms, stages, controls | sections 1 and 2 |
| Task corpus and leakage controls | section 7 |
| Measurement feasibility | section 8 |
| Statistical design | section 4 |
| Calibration pilot, budget, stop rules | section 10; uncalibrated; not authorized |
| Reconciliation | project state, `OD-46`/`OD-47`, roadmap, evidence index (`EV-MEAS-001`, `-REM`, `-G2`) |

**Measurement probe (synthetic records, no model calls):** with partial token usage the per-accepted-unit ratio is `unknown`; with complete usage it is computed; quality score, verification difficulty, budget, run order and a wait-cause phase are refused by the closed schema.

**Final checks** on the committed head are recorded in the pull request with hosted CI.

**Limits:** design only, nothing about agent or framework performance was measured; no task package, grader or harness exists; comparator and Codex compatibility are untested; prices are list prices read on 2026-11-30; sample sizes are approximations assuming independent observations; the agent authored and checked the design, with no independent review. This mission's evidence is local, unencrypted and not yet indexed (OD-36).
