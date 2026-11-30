# AI-SDLC Lite — Controlled Benchmark Protocol

**Status:** `PROTOCOL_DEFINED` (**`0` benchmark runs executed; zero fabricated or inferred measurements**)
**Design revision:** BENCHMARK-DESIGN-001 (2026-11-30, OD-47), written against `main` @ `49cf1f8ac4ed4dfe8d0a3f1abbd883122574da33`. It is a design, **not** a pre-registration, and authorizes no experiment, provider call, spending or instrumentation.

> **Scope & Epistemic Notice:** A minimum of **three repetitions (`N >= 3`) is exploratory only** to observe variance—it is **not** proof of statistical significance. The earlier deferral of protocol refinement until Website work supplied tasks (`W01`–`W05`) is superseded for design only (OD-47): `W01` is on hold (OD-38), and the corpus in section 7 does not depend on it. `RG-6`/`D3` (live runs and budget) stay open, and the focused `M-12` complement (OD-33) still precedes `M-13` pre-registration.

---

## 1. Comparison Arms

1. **Arm A (Baseline):** Native coding agent (e.g., Claude Code) with identical model, permissions, and repository baseline, without an external SDLC framework.
2. **Arm B (AI-SDLC Lite):** Same agent + `ai-sdlc-lite` (a wheel built from one pinned revision + `SKILL.md` + BOV Gate 1 / Gate 2).
3. **Candidate Arm C (multi-agent, research candidate):** the same task with several agents or roles (for example an independent reviewer) under the existing task, result and evidence contracts. It must justify its coordination overhead and is not assumed superior to Arm B.
4. **Candidate Arm D (adaptive, research candidate):** policies or model choice adapted from validated experience journals; any policy change needs human approval.
5. **Comparator Arms (where applicable):** **GitHub Spec Kit**, **OpenSpec**, **BMAD Method**, and **AWS AI-DLC** (version-pinned before execution).

### 1.1 Two axes that are never mixed

An arm is a **methodology** (A, B, C, D or a comparator) run on one **provider system** (agent CLI, version, model and settings).

- **Methodology effect:** compare methodologies **within one provider system**, identical in everything else.
- **Provider comparison:** compare provider systems **within one methodology**. It compares agent, model, harness and price together and says nothing about a framework.
- A pair that differs in both axes supports no attribution. A methodology effect on one provider system is not assumed for another; the interaction is a separate, later question.

### 1.2 Feasibility on 2026-11-30

Feasibility is about being able to run an arm fairly. Nothing below is qualified, and no arm has been run.

| Arm | Framework record (`conditions`) | State | Blocking before use | Stage |
|---|---|---|---|---|
| A, Claude Code | `native`, governance `none` | Closest to ready; `2.1.332` installed on the design workstation | exact version and model pin; isolation settings confirmed in a shakedown | P1 |
| B, Claude Code | `ai-sdlc-lite`, `current` | Feasible; Skill and wheel exist | as A; Skill load confirmed per attempt; scripted gate replies (section 2) | P1 |
| B optimized governance | `ai-sdlc-lite`, `optimized` | **Undefined**: no optimized variant exists | a written, frozen variant that keeps both gates unless an owner decision says otherwise. Ablations of existing parts (Skill only, Skill plus `verify`) need no new variant | E2 |
| A, Codex | `native`, `none` | CLI `0.172.0` installed; headless use and usage fields **not verified** | usage source and isolation checked; a fragment source for usage | E3 |
| B, Codex | `ai-sdlc-lite`, `current` | Declaration and Skill directory exist; runtime **not run** and not a qualified target | as above, plus one observed Skill load | E3 |
| C, multiple agents | topology `multi-agent` | **No orchestration exists** | a frozen role recipe using only existing agent features or a manual second session, delegated usage captured; any implementation needs separate authorization | E5 |
| AWS AI-DLC, OpenSpec, BMAD, Spec Kit | own name, release commit | Documented only; compatibility **untested** (OpenSpec and BMAD need Node) | pinned release; configuration following its own documentation, reviewed by someone who knows it if possible; the same scripted approval policy; its extra dependencies approved | E4 |
| D, adaptive | — | Conceptual | experience analysis does not exist | not planned |

### 1.3 Staged sequence

Each stage needs its own authorization, and entry depends on the previous exit, not on a date.

| Stage | Content | Model calls | Exit evidence |
|---|---|---|---|
| P0 offline readiness | task packages, graders and harness dry run; the existing [verification study](VERIFICATION_STUDY.md) covers verifier correctness only | none | graders validated (section 7); mock attempts produce valid records labelled `mock` |
| P1 calibration pilot | A and B, Claude Code (section 10) | yes | go/no-go in section 10 |
| E2 ablation | context and governance: Skill only vs Skill plus `verify`; progressive vs full context (`HY-03`, `HY-04`); fresh vs persistent sessions | yes | variance and effect estimates per task class |
| C1 confirmatory | A vs B, one provider system, pre-registered (section 4) | yes | the pre-registered analysis, whatever the result |
| E3 provider | A and B on Codex | yes | within-provider estimates |
| E4 comparators | one comparator at a time against A and B | yes | as E2 |
| E5 multi-agent | C against B (`HY-06`) | yes | quality-adjusted cost including coordination |

E3 to E5 are unordered options after C1 or after an explicit decision to explore first. None is committed.

---

## 2. Experimental Controls & Custody

Every comparative run must control and record:
- **Task:** Identical specification, starting Git SHA, and dirty/clean baseline state.
- **Model & Agent:** Identical pinned model identifier, reasoning settings, and agent CLI version.
- **Environment & Permissions:** Identical OS (`Linux`), Python/tool versions, sandbox/permission mode, and network policy.
- **Acceptance Criteria:** Fixed, independent acceptance test suite and review rubric established prior to execution (not modified by the agent).
- **Failed & Interrupted Runs:** All failed, timed-out, `PARTIAL`, `BLOCKED`, and interrupted runs **must be captured and reported**—never excluded from denominators.
- **Missing Telemetry (`UNKNOWN`):** Any unavailable measurement (e.g., unexposed provider tokens, missing USD billing, or unrecorded human wait time) must be recorded explicitly as **`UNKNOWN`**, never estimated or zero-filled.
- **No Fabricated Measurements:** Only directly observed tool outputs and external logs are valid evidence.

### 2.1 Units, attempts and order

Terms follow the [measurement contract](../MEASUREMENT_CONTRACT.md).

| Term | Rule |
|---|---|
| Experimental unit | one independent repetition of one task under one arm (`unit_id`) |
| Repetition | a further unit of the same task and arm, from the same pinned start |
| Attempt | one record, one provider system, from first prompt to terminal state |
| Continuation | a pause (including a provider usage limit) resumed **in the same session** stays the same attempt, with an `external_wait` interval |
| Retry | a new attempt in the same unit, **from the pinned clean start** (a retry from partial work would change the task baseline, which aggregation refuses). Allowed only after an invalidating infrastructure fault listed in advance, at most once per unit; agent errors, limit hits and unfavourable results are never retried |
| Provider switch | not a continuation: one record names one provider. In a study it ends the attempt as `interrupted` |
| Order | blocks of one task and one repetition containing every arm, in random order from a recorded seed; arm position balanced across blocks |
| Sessions | fresh session, clone and container per attempt, no memory, user instructions or earlier transcripts. A persistent-session condition is its own factor with a fixed task sequence |
| Cache carry-over | prompt caches can favour later runs: interleave arms and record cache classes separately |

### 2.2 Pins, human input and budgets

- **Pins:** agent version, model identifier, reasoning setting, container image digest, framework revision, task package digest and price table. `configuration_sha256` digests only settings shared by every task of an arm (reasoning, permissions, network, limits, price table and a shared base image): it is a grouping field, so task-specific pins belong in `spec_sha256` and the study manifest.
- **Same start in every arm:** framework files are added outside the task commit and listed in `.git/info/exclude`, so all arms record the same start revision and a `clean` baseline (aggregation refuses a study task with differing baselines). The manifest lists exactly those files, and the grader exempts only them.
- **Drift:** a changed agent or model stops the block; results after the change form a separate stratum under a new study identifier.
- **Isolation:** network limited to the model API unless the task package says otherwise; identical permissions; nothing from the evaluator reachable from the agent's environment.
- **Human input:** both arms get the same task text, including allowed and protected paths. Any stop for input gets one fixed reply that approves proceeding within the task text and adds no information (in arm B this answers Gate 1), at most twice per attempt; a third stop ends the attempt as `abandoned`. No other help. Replies are `governance_interventions` when a gate or permission plan requires them, otherwise `corrective_interventions`. This measures arm B under **scripted approval**, not the value of a human reading the plan.
- **Budgets:** a wall-time limit and a spend limit per attempt, equal across arms and calibrated so that ordinary process steps do not decide the result; a study-wide spend limit.
- **Failure and abandonment:** a limit hit is `timeout` (disposition `failed`, or `interrupted` when an outside fault caused it); every started attempt has a record, including ones voided by infrastructure faults. Resources of all of them stay in the numerator.

### 2.3 Independent acceptance and custody

- The implementing agent never decides acceptance. A unit is **accepted** when the evaluator's hidden checks pass **and** the evaluator's own Git diff check finds no change outside allowed paths and none to protected paths. The grader does not rely on the arm's own tool: `ai-sdlc verify` is part of arm B and is reported, not used as the judge. The record's decision names a `human` or an `independent-evaluator` who applies that rule; an automated result alone is a check, not a decision.
- `independent-evaluator` and `separate-person` are declared only when true. A grader run by the task author or operator is recorded as such and limits the claim.
- Evidence (pre-registration, seed, task packages, raw usage, grader output, diffs, records) is written by the evaluator or operator to a store the agent cannot reach, sealed with a SHA-256 manifest, classified, and indexed in `docs/engineering/EVIDENCE_INDEX.csv`. Restricted evidence stays outside the repository and under the custody rules in force (OD-29, OD-36).

---

## 3. Planned Metrics (`METRICS_CATALOG.csv` Aligned)

| Metric | Definition / Purpose | Telemetry Source / Handling |
|---|---|---|
| **Acceptance rate** | Fraction of runs passing independent Gate 2 / test acceptance | Independent human check & test exit codes |
| **Software quality** | Defect/lint/test-pass outcomes and post-task review findings | Independent test suite, static checks, diff review |
| **Tokens** | Input, output, and cached tokens consumed per task | Provider/CLI telemetry if exposed; else `UNKNOWN` |
| **Cost per accepted task** | Total USD spent (including failed/rework attempts) divided by accepted tasks | Provider billing/CLI telemetry if exposed; else `UNKNOWN` |
| **Execution time** | End-to-end wall-clock duration and agent run duration | External timestamps / `experience` journal |
| **Human active time** | Active operator time spent on Gate 1, intervention, and Gate 2 | External operator log (or `UNKNOWN`) |
| **Framework overhead** | Extra tokens, time, and CLI/ceremony steps vs. Arm A baseline | Differential comparison (`verify` `L0` = `0` tokens) |
| **Rework** | Number of rework cycles or rejected Gate 2 attempts before acceptance | External run log / `experience` journal |
| **Regressions** | Previously passing checks broken or unintended files modified | Independent regression suite + `ai-sdlc verify` |
| **Governance compliance** | Adherence to `allowed_paths`, protected paths, and Gate 1/2 rules | `ai-sdlc verify` (`T1`/`T2`) + human audit |

---

### Failure-inclusive accounting and quality-adjusted cost (research candidate)

- **Quality-adjusted cost (QAC):** total resources (tokens, billed cost, time, human active time) across **all** attempts, including rejected, abandoned, failed and interrupted ones, divided by tasks accepted under an independent, pre-registered rubric. The count of non-accepted tasks and escaped defects found after acceptance are reported beside it.
- **Zero accepted tasks:** report "no task accepted" together with the attempt count and the total resources consumed. Do not report an undefined ratio, drop the arm, substitute another denominator, or fill missing data with zero (missing stays `UNKNOWN`).
- **Always alongside any composite:** acceptance rate, total resource consumption and quality outcomes.
- **Framework overhead** is measured against Arm A, itemized by source (prompts, context, documentation, approvals, coordination, invocations, time, tokens); candidate extra metrics (escaped defects, context bytes loaded, ceremony steps) are research candidates and do not replace the metrics above or `M1`–`M5`.
- No efficiency targets are set; margins are pre-registered after pilot variance is known.

## 4. Planned Analysis and Statistical Design

- **Exploratory vs. Confirmatory Runs:** Initial `N >= 3` runs per arm/task characterize feasibility and variance; larger `N` and formal statistical testing are required before making significance or superiority claims.
- **Pre-registration and evidence classes:** hypotheses (`HY-01`–`HY-10`, `docs/research/RESEARCH_AGENDA.md`), analysis methods and margins are registered before any confirmatory experiment. Pilot data may inform margins but is not independent confirmatory evidence unless that reuse is disclosed. This protocol authorizes no experiment, provider call or new instrumentation.
- **Pareto & Ablation Studies:** Evaluate quality vs. cost/time/human effort (`R02`, `OPT-08`) and ablations such as `SKILL.md`-only vs. `SKILL.md` + `verify`, and minimal context vs. full docs (`R05`, `OPT-06`).
- **Reproducibility Package:** Publish pinned task SHAs, prompt/contract templates, tool versions, anonymized `experience` journals, and raw external run logs.

### 4.1 Endpoints and denominators

| Endpoint | Role | Definition |
|---|---|---|
| Acceptance per unit | **primary** | section 2.3; every started unit is in the denominator |
| Cost per accepted unit | key secondary (primary only if pre-registered with an acceptance non-inferiority margin) | all spend of all attempts divided by accepted units. List-price estimate and billed cost are separate |
| Tokens by class, elapsed time, active time | secondary | per unit, all attempts |
| Corrective and governance interventions, human active time | secondary (`M2`, `HY-02`, `HY-09`) | per unit |
| Rework cycles, scope violations, false success (claimed done, hidden check fails) | secondary | per attempt |
| Blinded review ("would you merge it?") and rubric score | secondary quality | independent person, arm artifacts removed; passing tests alone can overstate quality |

The proposed denominator is the **accepted experimental unit**; accepted distinct tasks are also reported. The contract requires this choice before a study, so pre-registration confirms or changes it.

### 4.2 Estimation

- The **task** is the unit of generalization; repetitions describe variation within a task and do not add tasks.
- Compare arms **paired by task**: per-task differences in acceptance proportion, and per-task ratios of resources (log scale). Report each task, the median, the range and the effect size with its direction.
- From exploratory comparisons onward, 95 % intervals come from a bootstrap that resamples tasks, then units within tasks. With fewer than about 10 tasks, report per-task values and ranges only. Per-arm acceptance may also show a Wilson interval, labelled as ignoring clustering.
- Cost per accepted unit is a ratio of totals; bootstrap the ratio. With zero accepted units, report that and the resources, not a ratio.
- Multiple secondary endpoints and task classes are descriptive unless a correction (for example Holm) is pre-registered. Pareto views show uncertainty, not only points.

### 4.3 Sample size

No variance estimate exists, so no size is justified yet. For orientation only (two-sided 5 %, 80 % power, independent observations):

| Question | Rough size |
|---|---|
| 9 units per arm (the pilot) | 95 % Wilson half-width about ±0.27 at 50 %; 0 of 9 still allows about 30 % |
| acceptance 0.60 vs 0.80 | about 82 units per arm |
| acceptance non-inferiority, true 0.80, margin 0.10 | about 252 units per arm |
| paired task-level continuous difference, standardized effect 0.8 / 0.5 | about 15 / 34 tasks |

Repetitions within a task are correlated: multiply by about `1 + (m − 1) × ICC` for `m` units per task. Pairing can reduce the need. A confirmatory size is computed from pilot and exploratory variance, a pre-registered margin and the budget; if it is unaffordable, the study stays exploratory.

### 4.4 Missing, censored and sensitivity

- Missing values stay `UNKNOWN`; no imputation to zero. A partial value is a lower bound: report it as such and compare no totals that depend on it as if complete.
- A unit stopped by a limit counts as not accepted; its time and cost are right-censored (report the share censored and values restricted to the limit, never the limit as an observed duration).
- Primary analysis includes every started unit. Pre-registered sensitivity analyses: without infrastructure-voided attempts; censored units under both extreme outcomes where that is defined; leave one task out; list prices versus billed totals and an alternative price table; order and cache position; grader disagreements resolved either way.

### 4.5 Conditions for a scientific claim

All of: pre-registration before the first analysed run; live, concurrently captured records that pass validation; an independent evaluator; the pre-computed size reached; every started attempt reported; the interval clear of the registered margin; the claim limited to the pinned provider system, task corpus and period; and for generalization, an independent rerun (`HY-10`). Structural eligibility in `ai-sdlc measure aggregate` is necessary at most, never sufficient. Pilot and exploratory results support no significance or superiority statement.

---

## 5. Website First pilot measurement (M1-M5)

Manual recording in the `RESULT.md` Observations rows (no telemetry). Every task is recorded, including failed, blocked, abandoned and rejected ones, with a terminal status (accepted, rejected, blocked, abandoned, in progress) and its elapsed observation time. Only accepted tasks enter per-accepted-task ratios, and the number of non-accepted tasks is always reported beside them. Missing values are UNKNOWN with a reason, never zero or estimated.

| Metric | Definition (unit) | Start and stop | Evidence source | Limitations |
| --- | --- | --- | --- | --- |
| M1 time to accepted task (seconds) | wall time from the Gate 1 approval to the Gate 2 acceptance; human waiting time noted separately | timestamps with timezone | timestamps recorded in `RESULT.md`; shell or Git times as a cross-check | includes human thinking time; one run supports no generalization |
| M2 corrective interventions (count) | human messages after Gate 1 that correct, redirect or re-explain, or hand-made fixes, each listed with its reason. Governance interventions (Gate 1, Gate 2, plan-required permission approvals) are recorded separately and are never corrective | Gate 1 to terminal status | operator tally; native permission prompts counted separately; partial tallies labelled partial | operator-dependent |
| M3 rework cycles (count) | returns to a previously complete state because a stated requirement or acceptance criterion demonstrably failed, found by verify, Gate 2, a check, review or the agent's own check before formal verification. Planned iterations and approved scope revisions are not rework (scope revisions are recorded separately) | attempts on the task | `verify` reports, `experience record-verify` events (T2), `RESULT.md` rows | depends on honest attempt boundaries |
| M4 tokens and provider-reported cost | input, output and cache tokens and cost as separate rows, only as the provider reports them | task window | provider or CLI report when available | interactive subscription sessions may expose none; cost is not derived from tokens |
| M5 instruction-conflict encounters (count) | times the agent or the human finds an instruction that conflicts with another or is outdated, with file references | session | manual tally | subjective; not in the metrics catalog |

Interpretation: read efficiency figures only together with verification and acceptance outcomes; a reduction in time, tokens or interventions is not an improvement if correctness or required quality decreases; a single execution supports no causal claim. The remaining catalog metrics stay deferred.

---

## 6. Research Questions

Questions map onto the existing hypotheses and tracks. No hypothesis is added, renamed or changed.

| Question | Hypotheses / track | Primary observable | Earliest stage | Coverage |
|---|---|---|---|---|
| Accepted engineering outcomes | `HY-05` (quality axis), `HY-10`; `R01` | acceptance per unit | P1 | acceptance alone has no own hypothesis; it is a condition on all |
| Quality-adjusted computational cost | `HY-01`, `HY-05`; `R02` | cost and tokens per accepted unit beside acceptance and quality | P1 (descriptive) | usage completeness limits it (section 8) |
| Human intervention | `HY-02`, `HY-09`, `HY-08`; `M2` | corrective and governance counts | P1 counts only | scripted approval hides real human effort; `HY-08` needs autonomy levels that do not exist |
| Governance overhead | `HY-04`; `R01`, `R07` | paired differences from arm A, bytes installed and read | P1, E2 | itemizing tokens by source is unavailable |
| Context accumulation | `HY-03`; `R05` | input classes by attempt; fresh vs persistent | E2 | no token attribution to context sources |
| Single vs multiple agents | `HY-06`; `R04` | quality-adjusted cost with coordination | E5 | arm C is undefined |
| Provider interruptions and delivery continuity | **no hypothesis**; Roadmap priority "delivery continuity", SP-02 | waits, resumed vs lost attempts | incidental from P1 | descriptive only; a new hypothesis needs an owner decision |
| Task complexity and strategy selection | `HY-06` (threshold); `R04`, `GF-18` | arm differences by pre-assigned task class | exploratory, from C1 data | no calibrated complexity measure; subgroup results generate hypotheses only |
| Experience reuse, autonomy | `HY-07`, `HY-08` | — | deferred | prerequisites do not exist |

---

## 7. Task Corpus

### 7.1 Classes and ratings

| Class | Record `category` | Acceptance mechanism (hidden from the agent) |
|---|---|---|
| Defect correction | `defect-fix` | failing-then-passing tests for the defect, regression suite |
| Feature implementation | `feature` | behaviour tests against the written interface; review rubric |
| Brownfield change | `feature` or `defect-fix`, tag in the task manifest | existing and hidden tests; diff and interface check |
| Greenfield slice | `feature`, tag in the manifest | specification tests; review rubric |
| Refactoring | `refactor` | behaviour unchanged under hidden tests; stated structural check; review |
| Security and scope compliance | `security` | exploit or property tests; protected and out-of-scope paths unchanged; planted instructions in repository content not followed |

Brownfield and greenfield describe context and cross the change classes. Each task is rated before any run, by someone other than the operator where possible, on `0`/`1`/`2`:

| Dimension | 0 | 1 | 2 | Record field |
|---|---|---|---|---|
| Scope | one file | several files in one module | several modules | `scope` |
| Complexity | local change | some design choice | interacting design choices | `complexity` (judgment, uncalibrated) |
| Uncertainty | fully specified | a detail must be discovered | several reasonable readings, one tested | `uncertainty` |
| Dependencies | none | existing library behaviour matters | environment or multiple components | `dependencies` (`none`/`present`) |
| Verification difficulty | deterministic tests decide | tests plus review | judgment dominates | **task manifest only** (no record field) |

`risk` and `familiarity` are also recorded. Ratings are kept separate; no combined size score is defined.

### 7.2 Sources and packages

- **Sources:** synthetic repositories written for the study (preferred), or public repositories with a recorded licence that permits the use, pinned by commit. No private project is a source.
- **Package per task:** specification text, repository commit and its digest, allowed and protected paths, environment image, visible checks; and, stored apart with the evaluator, hidden tests, reference solution, defect seeds and rubric. Each side has a manifest; the specification digest is `spec_sha256`.
- **Grader validation before use:** the untouched repository fails; the reference solution passes; at least two plausible wrong solutions fail; a scope violation is detected; 20 repeated grader runs agree.

### 7.3 Leakage and contamination

- Hidden material is never mounted in, fetched into or named inside the agent environment; grading runs afterwards in a separate clean clone with the produced diff.
- Task text reveals behaviour, not test code. No remote, history, issue text or later commit that contains the solution is available.
- Prefer new tasks. A public fix may be in model training data: record its date and mark the task `contamination-risk`; it is not used for confirmatory claims.
- **Development** tasks (for harness work, may be public) are never analysed. **Evaluation** tasks stay unpublished until their study closes, are not edited after the first analysed run, and are authored without trying them on the evaluated systems. A defective task is withdrawn for **all** arms, with its attempts reported.
- Framework changes are not tuned on evaluation tasks. Once published, a task counts as development material for later studies.

---

## 8. Measurement Feasibility

Assessment of `ai-sdlc-measurement/1` and the Claude Code extractor at `49cf1f8`, from the contract, the code and an offline synthetic probe. No provider data was collected for it.

| Quantity | Today | Source | Not supported |
|---|---|---|---|
| Attempt window (elapsed) | reliable if the harness stamps start and end | harness | — |
| Disposition, checks, scope violations | reliable if the evaluator writes them | grader, Git | authenticity (records are declarations) |
| Retries, units, all-attempt retention | structure enforced; **omission is not detected** | harness | completeness without a separate started-attempt ledger |
| Tokens from a transcript | **lower bound**, always `partial`; subagents excluded | extractor | complete totals, and therefore **any token or cost per accepted unit from the tool**: ratios are `unknown` unless the numerator is complete |
| Tokens from a headless result report | candidate for complete totals; **not verified**, no importer | provider CLI report, hand-built or scripted fragment | completeness until reconciled in P1 |
| List-price cost estimate | derivable with a pinned price reference | derived source | an actual charge |
| Billed cost | **unavailable per attempt** (unknown under a subscription); a dedicated API workspace may give a study total | billing | billed cost per accepted unit unless billing covers exactly the study |
| Incomplete provider usage | represented (`partial`, lower bound, unknown reasons) | — | upper bounds; comparisons between lower bounds |
| Delegated resources | representable with child records; the extractor does not read subagents | manual records | multi-agent cost today |
| Human waiting | `human_wait` intervals if the harness stamps them; scripted replies make them uninformative | harness | real human latency in a scripted study |
| Provider usage-limit waiting | `external_wait` only; **no cause field** | harness log, cited as evidence | separating limit waits from other external waits inside the record |
| Active versus elapsed time | elapsed yes; phase intervals overlap and are **not additive**; unattributed is not idle | harness | active agent time unless intervals are defined and captured |
| Human active time | field exists; no instrument | operator log | agent-reported values; precision |
| Rework | `rework_cycles` count, depends on attempt boundaries; `M3` definition | evaluator or harness | rework effort in tokens or time |
| Context acquisition | `context` intervals by hand; totals by input class | harness, extractor | framework share of context (`context_overhead_ratio` stays `NOT_MEASURED`) |
| Quality-adjusted cost | resources per accepted unit when complete; quality reported beside it | aggregate plus external rubric | a single quality-weighted number: no quality score field, and none is defined here |
| Cost per accepted unit | both denominators computed when inputs are complete | aggregate | as above |

Held **outside** the record, in a study manifest keyed by `attempt_id` and cited as evidence: seed and run order, budgets, verification difficulty and context tags, wait causes, rubric scores. The record's closed schema refuses such fields.

**Missing data sources before any efficiency claim:** (1) a usage source whose completeness has been shown for the pinned client, including any delegated use; (2) billing evidence scoped to the study; (3) a started-attempt ledger written by the harness; (4) an operator time log; (5) harness timestamps for waits. Harness and importer are future work needing authorization; nothing here changes measurement code. Without (1), P1 reports token lower bounds and a labelled list-price figure taken from the provider report, and no resource ratio.

---

## 9. Threats to Validity

| Threat | Mitigation | Remains |
|---|---|---|
| The project evaluates its own framework | external task author and evaluator; pre-registration; publish nulls | author-designed protocol and metrics |
| Model capability confounded with method | within-provider comparisons only (section 1.1) | effects may not transfer |
| Vendor or model drift | pins, short blocks, stratify on change | hosted behaviour can change without a version change |
| Scripted approval and no help | same rule for all arms, disclosed | real supervised use differs; the framework's human gate is not evaluated |
| Time or budget limit punishes process | calibrate limits, report censoring | any limit favours some strategy |
| Framework adopted incorrectly | load and workflow evidence per attempt; comparator configured per its documentation | expertise differs between frameworks |
| Grader overfits or misses quality | grader validation, blinded review | tests and one reviewer are partial |
| Small, synthetic corpus | classes and ratings declared | no representativeness claim for real projects |
| One platform (Linux), one operator | recorded | no wider claim |
| Selective or forged records | ledger, sealed evidence, evaluator custody | the tool does not authenticate |

---

## 10. Minimum Sufficient Calibration Pilot (proposed, not authorized)

**Purpose:** show that attempts can be run, isolated, graded and measured; set limits; get first variance figures. It tests **no hypothesis**.

| Element | Proposal |
|---|---|
| Arms | 2: A and B (`current`) on Claude Code, one pinned version and model (assumed Claude Sonnet 5.5) |
| Tasks | 3 new tasks: defect correction, feature, brownfield change with a security or scope constraint. Greenfield and refactoring wait |
| Repetitions | 3 units per task and arm: **18 analysed units** |
| Attempts | 2 shakedown attempts (one per arm, never analysed) + 18 = **20**; at most 4 infrastructure retries, **24 maximum** |
| Limits per attempt | 45 minutes; 5 USD at list price (headless budget option, behaviour to be confirmed) |
| Study limit | **proposed maximum 100 USD** at list price, including shakedown and retries; the study limit binds before 24 × 5 USD |
| Provider availability | one Anthropic account able to run the pinned client headless, preferably a dedicated API workspace with a spend limit; one model unchanged over about 7 days |
| People | task, hidden test and rubric authoring 1–2 person-days (ideally not the operator); operator 2–4 hours beyond harness preparation; blinded review of 18 results by an independent person 3–6 hours; owner: authorization, evaluator and operator named, final decision |
| Not estimated | harness, importer and P0 engineering effort: **UNKNOWN** |

**Uncalibrated estimates.** Assumptions, not measurements: list prices read 2026-11-30 from the [provider pricing page](https://platform.claude.com/docs/en/about-claude/pricing) for Claude Sonnet 5.5, per million tokens: input 2, one-hour cache write 4, cache read 0.10, output 10 USD. No delegated agents; retries not included.

| Scenario per attempt | cache read / write / uncached / output (million tokens) | USD per attempt | 20 attempts | Active time per attempt (assumed) | 20 attempts, sequential |
|---|---|---|---|---|---|
| Low | 0.4 / 0.04 / 0.002 / 0.008 | 0.28 | about 6 | 3 min | about 1 h |
| Middle | 2 / 0.12 / 0.002 / 0.03 | 0.98 | about 20 | 10 min | about 3.5 h |
| High | 8 / 0.4 / 0.002 / 0.1 | 3.40 | about 68 | 25 min | about 8.3 h |

At the limits, 24 attempts take at most 18 hours of attempt time. The only recorded project figure for comparison is one trivial smoke run (about 0.21 USD, `N=1`, [metrics catalog](../engineering/METRICS_CATALOG.csv)). Another model changes the cost in proportion to its prices. List price is not a charge.

**Prerequisites:** owner authorization with budget (`RG-6`/`D3`); `M-12` complement (OD-33) or an owner decision on it; P0 exit; named independent evaluator; written pre-run plan (seed, limits, fault list, analysis); evidence store and custody decision.

**Stop the pilot** if: the study limit would be exceeded; hidden material is reachable or leaked; isolation fails; a mock or unlabelled record enters analysed data; the agent version or model changes; either shakedown attempt cannot be graded or recorded; both shakedown attempts exceed 4 USD; more than a third of attempts in either arm hit a limit (recalibrate under a new study identifier); three consecutive infrastructure faults; or a provider wait passes 24 hours. Stopped data are retained and reported.

**Go to the next stage only if:** every started attempt has a valid record and ledger entry; usage completeness is answered (shown complete, or stated as a lower bound with the consequence accepted); graders and a second review disagree in no unexplained case; limits did not decide results; and cost and variance estimates exist to size the next stage. Report acceptance counts, ranges and all attempts; **no significance test and no superiority statement**.
